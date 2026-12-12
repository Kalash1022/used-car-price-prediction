"""Compare large k values on the established Train/Validation split only."""

import argparse
import csv
import json
from pathlib import Path
import time

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.models.knn import KNNRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts.compare_knn_k_20261212 import metrics, multiple_k_predictions


SOURCE_RUN = "20261211T154918_44c9e632"
REFERENCE_RUNS = {2: "20261212T164416_e6562931", 5: "20261212T160922_73519366"}
NEW_K = (25, 30, 40, 50, 75, 100)
K_VALUES = (2, 5, *NEW_K)
OUTPUT = Path("reports/knn_large_k_comparison_20261213")


def main(usage_id):
    start = time.perf_counter()
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    metadata, bundle, split = load_run(SOURCE_RUN)
    dataset_path = Path("data/ml") / metadata["dataset_id"]
    dataset = verify_dataset(dataset_path)
    if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
        raise ValueError("Dataset fingerprint differs from source run")
    parts = partition_rows(read_rows(dataset_path / "observations.csv"), split)
    train, val = parts["train"], parts["validation"]
    assert_not_reserved(train + val)
    protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
    if protected & {row["group_id"] for row in train + val}:
        raise ValueError("Train/Validation contains protected groups")
    if not {row["group_id"] for row in parts["test"]}.issubset(protected):
        raise ValueError("Source Test groups are not protected")
    state = bundle["preprocessing"]
    prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
    if prep.to_dict() != state:
        raise ValueError("Train preprocessing differs from the source run")
    x_train, x_val = prep.transform(train), prep.transform(val)
    y_train, y_val = targets(train), targets(val)
    model = KNNRegressor(n_neighbors=max(K_VALUES)).fit(x_train, y_train / 1_000_000)
    del x_train
    print(f"Preflight OK; Train={len(train)}, Validation={len(val)}, k={K_VALUES}", flush=True)
    predictions = multiple_k_predictions(model, x_val, K_VALUES)
    for k, run_id in REFERENCE_RUNS.items():
        reference_path = Path("experiments") / run_id / "validation_predictions.csv"
        reference_rows = read_rows(reference_path)
        reference = {row["observation_id"]: float(row["knn"]) for row in reference_rows}
        ids = [row["observation_id"] for row in val]
        if len(reference) != len(reference_rows) or set(reference) != set(ids):
            raise ValueError(f"Reference k={k} observation IDs differ")
        if not np.allclose(predictions[k], [reference[item] for item in ids], rtol=1e-12, atol=1e-5):
            raise ValueError(f"Reference k={k} predictions differ")
    bands = {"under_500m": y_val < 500e6, "500m_to_under_1b": (y_val >= 500e6) & (y_val < 1e9),
             "1b_or_above": y_val >= 1e9}
    results = {str(k): {"overall": metrics(y_val, predictions[k]),
                        "price_bands": {name: metrics(y_val[mask], predictions[k][mask])
                                        for name, mask in bands.items() if np.any(mask)}} for k in K_VALUES}
    OUTPUT.mkdir(parents=True)
    with (OUTPUT / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["observation_id", "actual_vnd", *[f"knn_k{k}" for k in K_VALUES]])
        writer.writerows([row["observation_id"], float(actual), *[float(predictions[k][i]) for k in K_VALUES]]
                         for i, (row, actual) in enumerate(zip(val, y_val)))
    summary = {"source_run": SOURCE_RUN, "reference_runs": REFERENCE_RUNS,
               "dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
               "split_id": split["split_id"], "usage_id": usage_id, "train_samples": len(train),
               "validation_samples": len(val), "k_values": list(K_VALUES), "new_k_values": list(NEW_K),
               "best_new_k_by_validation_mae": min(NEW_K, key=lambda k: (results[str(k)]["overall"]["mae_vnd"], k)),
               "results": results, "reference_predictions_match": True, "test_evaluated": False,
               "validation_predictions_sha256": sha256_file(OUTPUT / "validation_predictions.csv"),
               "script_sha256": sha256_file(Path(__file__)), "seconds": time.perf_counter() - start,
               "caveat": "Validation has been repeatedly used for development; independent Test not scored."}
    write_json(OUTPUT / "summary.json", summary)
    print(json.dumps({"best_new_k": summary["best_new_k_by_validation_mae"],
                      "results": {k: result["overall"] for k, result in results.items()},
                      "test_evaluated": False}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
