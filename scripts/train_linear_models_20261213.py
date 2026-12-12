"""Train ordinary and Ridge linear regression on the established development split."""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import time
import uuid

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.linear import OrdinaryLinearRegression, RidgeRegression
from car_price_ml.models.serialization import model_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage


SOURCE_RUN = "20261211T154918_44c9e632"
OUTPUT = Path("reports/linear_models_20261213")


def main(usage_id):
    started = time.perf_counter()
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    source_metadata, source, split = load_run(SOURCE_RUN)
    dataset_dir = Path("data/ml") / source_metadata["dataset_id"]
    manifest = verify_dataset(dataset_dir)
    if manifest["fingerprint"] != source_metadata["dataset_fingerprint"]:
        raise ValueError("Source dataset fingerprint mismatch")
    parts = partition_rows(read_rows(dataset_dir / "observations.csv"), split)
    train, val = parts["train"], parts["validation"]
    assert_not_reserved(train + val)
    protected = set(check_usage(usage_id, source_metadata["dataset_id"], "development")["blocked_groups"])
    if protected & {row["group_id"] for row in train + val}:
        raise ValueError("Train/Validation contains protected groups")
    if not {row["group_id"] for row in parts["test"]}.issubset(protected):
        raise ValueError("Source Test groups are not fully protected")
    state = source["preprocessing"]
    prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
    if prep.to_dict() != state:
        raise ValueError("Preprocessing differs from source Train-only fit")
    x_train, x_val = prep.transform(train), prep.transform(val)
    y_train, y_val = targets(train), targets(val)
    OUTPUT.mkdir(parents=True)
    write_json(OUTPUT / "preprocessing.json", prep.to_dict())
    settings = {"learning_rate": 0.03, "max_iterations": 10000, "tolerance": 1e-6}
    models = {"linear_regression": OrdinaryLinearRegression(**settings),
              "ridge_regression": RidgeRegression(**settings, ridge=0.01)}
    fitted, results, estimates = {}, {}, {}
    masks = {"under_500m": y_val < 500e6, "500m_to_under_1b": (y_val >= 500e6) & (y_val < 1e9),
             "1b_or_above": y_val >= 1e9}
    print(f"Preflight OK; Train={len(train)}, Validation={len(val)}, features={x_train.shape[1]}", flush=True)
    for name, model in models.items():
        print(f"Fitting {name}: ridge={model.params['ridge']}, max_iterations={model.params['max_iterations']}", flush=True)
        atomic_json(OUTPUT / "progress.json", {"status": "running", "current": name, "completed": results})
        begin = time.perf_counter()
        model.fit(x_train, y_train / 1_000_000)
        train_estimate = model.predict(x_train) * 1_000_000
        estimate = model.predict(x_val) * 1_000_000
        estimates[name] = estimate
        fitted[name] = model_payload(model)
        write_json(OUTPUT / (name + ".json"), fitted[name])
        results[name] = {"params": model.params, "converged": model.converged, "iterations": model.n_iterations,
                         "initial_loss": model.loss_history[0], "final_loss": model.loss_history[-1],
                         "train": regression_metrics(y_train, train_estimate),
                         "validation": regression_metrics(y_val, estimate),
                         "validation_by_price": {key: regression_metrics(y_val[mask], estimate[mask])
                                                 for key, mask in masks.items() if np.any(mask)},
                         "seconds": time.perf_counter() - begin,
                         "model_sha256": sha256_file(OUTPUT / (name + ".json") )}
        atomic_json(OUTPUT / "progress.json", {"status": "running", "completed": results})
        print(f"Completed {name}: Validation MAE={results[name]['validation']['mae_million_vnd']:.3f} million, "
              f"converged={model.converged}, iterations={model.n_iterations}", flush=True)
    selected = min(fitted, key=lambda name: (results[name]["validation"]["mae_vnd"], name))
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    bundle = {"schema_version": 1, "run_id": run_id, "dataset_id": source_metadata["dataset_id"],
              "dataset_fingerprint": manifest["fingerprint"], "split_id": split["split_id"],
              "target": "asking_price_vnd", "target_scale_vnd": 1_000_000,
              "preprocessing": prep.to_dict(), "selected_model": selected, "models": fitted, "scope": source["scope"]}
    experiments, models_root = Path("experiments"), Path("saved_models")
    with tempfile.TemporaryDirectory(prefix=".linear-building-", dir=experiments) as temporary:
        staging = Path(temporary)
        model_staging = staging / "model"
        model_staging.mkdir()
        write_json(model_staging / "bundle.json", bundle)
        write_json(staging / "splits.json", split)
        with (staging / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "group_id", "actual_price_vnd", *fitted])
            writer.writerows([row["observation_id"], row["group_id"], float(actual),
                              *[float(estimates[name][i]) for name in fitted]]
                             for i, (row, actual) in enumerate(zip(val, y_val)))
        scores = {name: {"overall": result["validation"]} for name, result in results.items()}
        write_json(staging / "metrics.json", {"validation": scores})
        metadata = {"schema_version": 1, "run_id": run_id, "dataset_id": source_metadata["dataset_id"],
                    "dataset_fingerprint": manifest["fingerprint"], "split_id": split["split_id"],
                    "created_at": datetime.now(timezone.utc).isoformat(), "source_run_id": SOURCE_RUN,
                    "usage_id_before_training": usage_id, "partition_sizes": {name: len(rows) for name, rows in parts.items()},
                    "selected_model": selected, "selection_metric": "validation_mae_vnd",
                    "validation_scores": scores, "config": {name: model.params for name, model in models.items()},
                    "preprocessing_fit_partition": "train", "feature_count": x_val.shape[1],
                    "linear_converged": models["linear_regression"].converged,
                    "linear_iterations": models["linear_regression"].n_iterations,
                    "ridge_converged": models["ridge_regression"].converged,
                    "ridge_iterations": models["ridge_regression"].n_iterations,
                    "small_dataset_run": False, "test_evaluated": False,
                    "model_sha256": sha256_file(model_staging / "bundle.json"),
                    "split_sha256": sha256_file(staging / "splits.json"), "source_sha256": source_hash(),
                    "script_sha256": sha256_file(Path(__file__)), "seconds": time.perf_counter() - started}
        write_json(staging / "manifest.json", metadata)
        (staging / "report.md").write_text(
            f"# Ordinary and Ridge Linear Regression\n\nRun `{run_id}`; selected on Validation: `{selected}`.\n\n"
            "Validation was used for model selection; Test was not scored.\n", encoding="utf-8")
        model_staging.rename(models_root / run_id)
        staging.rename(experiments / run_id)
    summary = {"run_id": run_id, "source_run": SOURCE_RUN, "dataset_id": source_metadata["dataset_id"],
               "dataset_fingerprint": manifest["fingerprint"], "split_id": split["split_id"], "usage_id": usage_id,
               "train_samples": len(train), "validation_samples": len(val), "target": "asking price in VND, scaled to millions",
               "selected_model": selected, "results": results, "test_evaluated": False,
               "caveat": "Validation has been used repeatedly for development; independent Test was not scored."}
    write_json(OUTPUT / "summary.json", summary)
    atomic_json(OUTPUT / "progress.json", {"status": "complete", "run_id": run_id, "completed": results})
    print(json.dumps({"run_id": run_id, "selected_model": selected,
                      "results": {name: {"converged": result["converged"], "iterations": result["iterations"],
                                        "validation": result["validation"]} for name, result in results.items()},
                      "test_evaluated": False}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
