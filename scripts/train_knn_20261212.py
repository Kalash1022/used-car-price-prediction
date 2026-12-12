"""Train one KNN on the existing development split; never score the reserved Test."""

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import time
import uuid

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.knn import KNNRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage


SOURCE_RUN = "20261211T154918_44c9e632"
USAGE_ID = "usage-7bf66f6aea83b7af"
N_NEIGHBORS = 5


def write_bundle(path, header, model):
    """Stream dense KNN rows to avoid duplicating the entire matrix as Python objects."""
    with Path(path).open("w", encoding="utf-8", newline="\n") as stream:
        stream.write("{")
        for name, value in header.items():
            stream.write(json.dumps(name) + ":")
            json.dump(value, stream, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
            stream.write(",")
        stream.write('"models":{"knn":{"kind":"knn","state":{"schema_version":1,"params":')
        json.dump(model.params, stream, allow_nan=False, separators=(",", ":"))
        stream.write(',"X_train":[')
        for index, row in enumerate(model.X_train):
            if index:
                stream.write(",")
            json.dump(row.tolist(), stream, allow_nan=False, separators=(",", ":"))
        stream.write('],"y_train":')
        json.dump(model.y_train.tolist(), stream, allow_nan=False, separators=(",", ":"))
        stream.write("}}}}")


def main():
    started = time.perf_counter()
    metadata, original_bundle, split = load_run(SOURCE_RUN)
    dataset_dir = Path("data/ml") / metadata["dataset_id"]
    manifest = verify_dataset(dataset_dir)
    if manifest["fingerprint"] != metadata["dataset_fingerprint"]:
        raise ValueError("Dataset fingerprint differs from source run")
    parts = partition_rows(read_rows(dataset_dir / "observations.csv"), split)
    training, validation = parts["train"], parts["validation"]
    assert_not_reserved(training + validation)
    usage = check_usage(USAGE_ID, metadata["dataset_id"], "development")
    protected = set(usage["blocked_groups"])
    if protected & {row["group_id"] for row in training + validation}:
        raise ValueError("Train/Validation overlaps protected groups")
    if not {row["group_id"] for row in parts["test"]}.issubset(protected):
        raise ValueError("Usage ledger does not protect all source Test groups")

    state = original_bundle["preprocessing"]
    preprocessor = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(training)
    if preprocessor.to_dict() != state:
        raise ValueError("Train preprocessing differs from the source run")
    x_train, x_val = preprocessor.transform(training), preprocessor.transform(validation)
    y_train, y_val = targets(training), targets(validation)
    print(f"Preflight OK: Train={len(training)}, Validation={len(validation)}, features={x_train.shape[1]}", flush=True)
    model = KNNRegressor(n_neighbors=N_NEIGHBORS).fit(x_train, y_train / 1_000_000)
    del x_train
    print("KNN fitted; predicting Validation (this can take time).", flush=True)
    val_predictions = model.predict(x_val) * 1_000_000
    metrics = regression_metrics(y_val, val_predictions)
    print(f"Validation MAE={metrics['mae_million_vnd']:.3f} million VND; saving artifacts.", flush=True)

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    header = {"schema_version": 1, "run_id": run_id, "dataset_id": metadata["dataset_id"],
              "dataset_fingerprint": manifest["fingerprint"], "split_id": split["split_id"],
              "target": "asking_price_vnd", "target_scale_vnd": 1_000_000,
              "preprocessing": preprocessor.to_dict(), "selected_model": "knn",
              "scope": original_bundle["scope"]}
    experiments, saved_models = Path("experiments"), Path("saved_models")
    experiments.mkdir(exist_ok=True)
    saved_models.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".knn-building-", dir=experiments) as temporary:
        staging = Path(temporary)
        model_staging = staging / "model"
        model_staging.mkdir()
        write_bundle(model_staging / "bundle.json", header, model)
        write_json(staging / "splits.json", split)
        with (staging / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "group_id", "actual_price_vnd", "knn"])
            writer.writerows((row["observation_id"], row["group_id"], float(actual), float(predicted))
                             for row, actual, predicted in zip(validation, y_val, val_predictions))
        scores = {"knn": {"overall": metrics}}
        write_json(staging / "metrics.json", {"validation": scores})
        record = {"schema_version": 1, "run_id": run_id, "dataset_id": metadata["dataset_id"],
                  "dataset_fingerprint": manifest["fingerprint"], "split_id": split["split_id"],
                  "created_at": datetime.now(timezone.utc).isoformat(), "source_run_id": SOURCE_RUN,
                  "usage_id_before_training": USAGE_ID, "partition_sizes": {name: len(rows) for name, rows in parts.items()},
                  "selected_model": "knn", "selection_metric": "single_requested_model",
                  "validation_scores": scores, "config": {"knn": model.params},
                  "preprocessing_fit_partition": "train", "feature_count": x_val.shape[1],
                  "small_dataset_run": False, "test_evaluated": False,
                  "test_note": "Source Test and reserved candidate groups not scored; Validation has prior development exposure.",
                  "model_sha256": sha256_file(model_staging / "bundle.json"),
                  "split_sha256": sha256_file(staging / "splits.json"),
                  "source_sha256": source_hash(), "script_sha256": sha256_file(Path(__file__)),
                  "fit_and_validation_seconds": time.perf_counter() - started}
        write_json(staging / "manifest.json", record)
        (staging / "report.md").write_text(
            f"# KNN regression: {run_id}\n\n"
            f"Train: {len(training)}; Validation: {len(validation)}; k={N_NEIGHBORS}.\n\n"
            f"Validation MAE: {metrics['mae_million_vnd']:.3f} million VND; "
            f"RMSE: {metrics['rmse_million_vnd']:.3f} million VND; R²: {metrics['r2']}.\n\n"
            "Validation has been used previously for development; Test was not scored.\n",
            encoding="utf-8")
        model_staging.rename(saved_models / run_id)
        staging.rename(experiments / run_id)
    print(json.dumps({"run_id": run_id, "dataset_id": metadata["dataset_id"],
                      "train": len(training), "validation": metrics, "test_evaluated": False,
                      "model_bytes": (saved_models / run_id / "bundle.json").stat().st_size}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
