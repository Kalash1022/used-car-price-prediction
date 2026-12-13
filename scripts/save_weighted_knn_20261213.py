"""Save the selected weighted KNN for the existing prediction CLI."""

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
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

SOURCE = "20261211T154918_44c9e632"
USAGE = "usage-7ce4eaa468a8b9bc"
REPORT = Path("reports/knn_weighted_20261213")


def main():
    summary = json.loads((REPORT / "summary.json").read_text(encoding="utf-8"))
    if summary["best_by_validation_mae"] != "power1_k5":
        raise ValueError("Selection changed; review before saving")
    metadata, source, split = load_run(SOURCE)
    folder = Path("data/ml") / metadata["dataset_id"]
    dataset = verify_dataset(folder)
    if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
        raise ValueError("Dataset fingerprint mismatch")
    parts = partition_rows(read_rows(folder / "observations.csv"), split)
    train, val = parts["train"], parts["validation"]
    assert_not_reserved(train + val)
    protected = set(check_usage(USAGE, metadata["dataset_id"], "development")["blocked_groups"])
    if protected & {row["group_id"] for row in train + val}:
        raise ValueError("Protected group in development")
    if not {row["group_id"] for row in parts["test"]}.issubset(protected):
        raise ValueError("Source Test is not fully protected")
    state = source["preprocessing"]
    prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
    if prep.to_dict() != state:
        raise ValueError("Preprocessing differs from Train-only source")
    X, Xval = prep.transform(train), prep.transform(val)
    actual = targets(val)
    model = KNNRegressor(n_neighbors=5, weights="distance").fit(X, targets(train) / 1e6)
    estimates = model.predict(Xval) * 1e6
    reference = {row["observation_id"]: row for row in read_rows(REPORT / "validation_predictions.csv")}
    if set(reference) != {row["observation_id"] for row in val}:
        raise ValueError("Validation rows do not match the selection report")
    expected = np.asarray([float(reference[row["observation_id"]]["power1_k5"]) for row in val])
    if not np.allclose(estimates, expected, rtol=1e-12, atol=1e-5):
        raise ValueError("KNN model predictions differ from the selection experiment")
    score = regression_metrics(actual, estimates)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    header = {"schema_version": 1, "run_id": run_id, "dataset_id": metadata["dataset_id"],
              "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
              "target": "asking_price_vnd", "target_scale_vnd": 1_000_000, "preprocessing": prep.to_dict(),
              "selected_model": "knn", "scope": source["scope"]}
    with tempfile.TemporaryDirectory(prefix=".weighted-knn-", dir="experiments") as temporary:
        staging = Path(temporary)
        model_staging = staging / "model"
        model_staging.mkdir()
        write_bundle(model_staging / "bundle.json", header, model)
        write_json(staging / "splits.json", split)
        with (staging / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "group_id", "actual_price_vnd", "knn"])
            writer.writerows((row["observation_id"], row["group_id"], float(value), float(predicted))
                             for row, value, predicted in zip(val, actual, estimates))
        scores = {"knn": {"overall": score}}
        write_json(staging / "metrics.json", {"validation": scores})
        record = {"schema_version": 1, "run_id": run_id, "dataset_id": metadata["dataset_id"],
                  "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
                  "created_at": datetime.now(timezone.utc).isoformat(), "source_run_id": SOURCE,
                  "usage_id_before_training": USAGE, "partition_sizes": {key: len(rows) for key, rows in parts.items()},
                  "selected_model": "knn", "selection_metric": "validation_mae_vnd",
                  "selection_report_sha256": sha256_file(REPORT / "summary.json"),
                  "validation_scores": scores, "config": {"knn": model.params},
                  "preprocessing_fit_partition": "train", "feature_count": X.shape[1],
                  "small_dataset_run": False, "test_evaluated": False,
                  "test_note": "Validation reused; source and reserved Test not scored",
                  "model_sha256": sha256_file(model_staging / "bundle.json"),
                  "split_sha256": sha256_file(staging / "splits.json"),
                  "source_sha256": source_hash(), "script_sha256": sha256_file(Path(__file__))}
        write_json(staging / "manifest.json", record)
        (staging / "report.md").write_text(
            f"# Weighted KNN {run_id}\n\nTrain {len(train)}; Validation {len(val)}; "
            f"k=5, inverse distance. MAE {score['mae_million_vnd']:.3f} million VND. "
            "Validation has been repeatedly used; Test was not scored.\n", encoding="utf-8")
        model_staging.rename(Path("saved_models") / run_id)
        staging.rename(Path("experiments") / run_id)
    print(json.dumps({"run_id": run_id, "metrics": score, "test_scored": False}), flush=True)


if __name__ == "__main__":
    main()
