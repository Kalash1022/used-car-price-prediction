"""Compare requested KNN k values on one protected development split."""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import time
import uuid

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.knn import KNNRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts.train_knn_20261212 import write_bundle


SOURCE_RUN = "20261211T154918_44c9e632"
REFERENCE_RUN = "20261212T160922_73519366"
OUTPUT = Path("reports/knn_k_comparison_20261212")
K_VALUES = (1, 3, 5, 7, 10, 15, 20)


def multiple_k_predictions(model, X, values):
    """Use the same Euclidean distances and index tie-break as KNNRegressor."""
    matrix = model.X_train
    norms = np.einsum("ij,ij->i", matrix, matrix)
    result = {k: np.empty(len(X), dtype=np.float64) for k in values}
    maximum = max(values)
    for start in range(0, len(X), 32):
        query = X[start:start + 32]
        distances = np.einsum("ij,ij->i", query, query)[:, None] + norms[None, :]
        distances -= 2.0 * (query @ matrix.T)
        if not np.isfinite(distances).all():
            raise ValueError("Nonfinite KNN distance")
        np.maximum(distances, 0.0, out=distances)
        for offset, distance in enumerate(distances):
            threshold = np.partition(distance, maximum - 1)[maximum - 1]
            closer = np.flatnonzero(distance < threshold)
            tied = np.flatnonzero(distance == threshold)[:maximum - len(closer)]
            selected = np.concatenate((closer, tied))
            ordered = selected[np.lexsort((selected, distance[selected]))]
            cumulative = np.cumsum(model.y_train[ordered])
            for k in values:
                result[k][start + offset] = cumulative[k - 1] / k * 1_000_000
    return result


def metrics(actual, prediction):
    errors = prediction - actual
    return {**regression_metrics(actual, prediction),
            "median_ae_million_vnd": float(np.median(np.abs(errors)) / 1e6),
            "within_20_percent": int(np.sum(np.abs(errors) <= 0.2 * actual)),
            "mean_signed_error_million_vnd": float(np.mean(errors) / 1e6)}


def main(usage_id):
    started = time.perf_counter()
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    meta, source, split = load_run(SOURCE_RUN)
    folder = Path("data/ml") / meta["dataset_id"]
    dataset = verify_dataset(folder)
    if dataset["fingerprint"] != meta["dataset_fingerprint"]:
        raise ValueError("Source dataset fingerprint mismatch")
    parts = partition_rows(read_rows(folder / "observations.csv"), split)
    train, val = parts["train"], parts["validation"]
    assert_not_reserved(train + val)
    usage = check_usage(usage_id, meta["dataset_id"], "development")
    protected = set(usage["blocked_groups"])
    if protected & {row["group_id"] for row in train + val}:
        raise ValueError("Development rows overlap protected groups")
    if not {row["group_id"] for row in parts["test"]}.issubset(protected):
        raise ValueError("Usage ledger does not protect every Test group")
    state = source["preprocessing"]
    prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
    if prep.to_dict() != state:
        raise ValueError("Preprocessing differs from reference Train-only state")
    x_train, x_val = prep.transform(train), prep.transform(val)
    y_train, y_val = targets(train), targets(val)
    model = KNNRegressor(n_neighbors=max(K_VALUES)).fit(x_train, y_train / 1_000_000)
    del x_train
    print(f"Preflight passed; Train={len(train)}, Validation={len(val)}; comparing k={K_VALUES}", flush=True)
    predictions = multiple_k_predictions(model, x_val, K_VALUES)
    expected_rows = read_rows(Path("experiments") / REFERENCE_RUN / "validation_predictions.csv")
    expected = {row["observation_id"]: float(row["knn"]) for row in expected_rows}
    if len(expected) != len(val) or set(expected) != {row["observation_id"] for row in val}:
        raise ValueError("Reference KNN Validation IDs differ")
    if not np.allclose(predictions[5], [expected[row["observation_id"]] for row in val], rtol=1e-12, atol=1e-5):
        raise ValueError("k=5 does not reproduce the existing KNN predictions")
    masks = {"under_500m": y_val < 500e6, "500m_to_under_1b": (y_val >= 500e6) & (y_val < 1e9),
             "1b_or_above": y_val >= 1e9}
    results = {str(k): {"overall": metrics(y_val, predictions[k]),
                        "price_bands": {name: metrics(y_val[mask], predictions[k][mask])
                                        for name, mask in masks.items() if np.any(mask)}} for k in K_VALUES}
    best = min(K_VALUES, key=lambda k: (results[str(k)]["overall"]["mae_vnd"], k))
    print(f"Best Validation MAE: k={best}, {results[str(best)]['overall']['mae_million_vnd']:.3f} million VND", flush=True)

    model.params["n_neighbors"] = best
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    header = {"schema_version": 1, "run_id": run_id, "dataset_id": meta["dataset_id"],
              "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
              "target": "asking_price_vnd", "target_scale_vnd": 1_000_000,
              "preprocessing": prep.to_dict(), "selected_model": "knn", "scope": source["scope"]}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".knn-k-building-", dir="experiments") as temporary:
        staging = Path(temporary)
        model_staging = staging / "model"
        model_staging.mkdir()
        write_bundle(model_staging / "bundle.json", header, model)
        write_json(staging / "splits.json", split)
        with (staging / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "group_id", "actual_price_vnd", "knn"])
            writer.writerows((row["observation_id"], row["group_id"], float(actual), float(pred))
                             for row, actual, pred in zip(val, y_val, predictions[best]))
        scores = {"knn": {"overall": results[str(best)]["overall"]}}
        write_json(staging / "metrics.json", {"validation": scores})
        record = {"schema_version": 1, "run_id": run_id, "dataset_id": meta["dataset_id"],
                  "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
                  "created_at": datetime.now(timezone.utc).isoformat(), "source_run_id": SOURCE_RUN,
                  "usage_id_before_training": usage_id, "partition_sizes": {name: len(rows) for name, rows in parts.items()},
                  "selected_model": "knn", "selection_metric": "validation_mae_vnd_over_k",
                  "validation_scores": scores, "config": {"knn": model.params, "candidate_k": list(K_VALUES)},
                  "preprocessing_fit_partition": "train", "feature_count": x_val.shape[1],
                  "small_dataset_run": False, "test_evaluated": False,
                  "model_sha256": sha256_file(model_staging / "bundle.json"),
                  "split_sha256": sha256_file(staging / "splits.json"), "source_sha256": source_hash(),
                  "script_sha256": sha256_file(Path(__file__)), "seconds": time.perf_counter() - started}
        write_json(staging / "manifest.json", record)
        (staging / "report.md").write_text(
            f"# KNN k comparison\n\nSelected k={best} on reused Validation; source Test was not scored.\n",
            encoding="utf-8")
        model_staging.rename(Path("saved_models") / run_id)
        staging.rename(Path("experiments") / run_id)

    OUTPUT.mkdir()
    with (OUTPUT / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["observation_id", "actual_vnd", *[f"knn_k{k}" for k in K_VALUES]])
        writer.writerows([row["observation_id"], float(actual), *[float(predictions[k][index]) for k in K_VALUES]]
                         for index, (row, actual) in enumerate(zip(val, y_val)))
    summary = {"source_run": SOURCE_RUN, "reference_knn_run": REFERENCE_RUN, "best_run": run_id,
               "dataset_id": meta["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
               "split_id": split["split_id"], "usage_id_before_training": usage_id,
               "train_samples": len(train), "validation_samples": len(val), "test_evaluated": False,
               "k_values": list(K_VALUES), "best_by_validation_mae": best, "k5_matches_reference": True,
               "results": results, "validation_predictions_sha256": sha256_file(OUTPUT / "validation_predictions.csv"),
               "caveat": "Validation was repeatedly used for development; independent Test not scored."}
    write_json(OUTPUT / "summary.json", summary)
    print(json.dumps({"best_run": run_id, "best_k": best, "results": {k: v["overall"] for k, v in results.items()},
                      "test_evaluated": False}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
