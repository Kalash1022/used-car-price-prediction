"""Score a saved refit on a whole dataset, separating training and holdout groups.

This is a diagnostic report, not an independent Test evaluation. No fitting or
model selection is performed and frozen Test results are never overwritten.
"""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path

import numpy as np

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset
from car_price_ml.evaluation import regression_metrics
from car_price_ml.holdout import load_holdout
from car_price_ml.quality import read_rows
from car_price_ml.refitting import load_refit, refit_predictions
from car_price_ml.training import targets


def report(run_id, dataset_id, data_dir=Path("data"), output_dir=Path(".")):
    data_dir, output_dir = Path(data_dir), Path(output_dir)
    metadata, bundle, ids = load_refit(run_id, output_dir)
    # Read-only verification of the complete, versioned dataset and source archive.
    dataset_dir = data_dir / "ml" / dataset_id
    manifest = verify_dataset(dataset_dir)
    rows = read_rows(dataset_dir / "observations.csv")
    if not rows:
        raise ValueError("Dataset contains no eligible observations")
    row_ids = [row["observation_id"] for row in rows]
    if len(row_ids) != len(set(row_ids)):
        raise ValueError("Dataset contains duplicate observation IDs")
    training_groups = set(ids["group_ids"])
    old_test_groups = set(ids["excluded_original_test_groups"])
    new_test_groups = set()
    if metadata.get("holdout_id"):
        _, _, holdout_rows = load_holdout(metadata["holdout_id"], data_dir)
        new_test_groups = {row["group_id"] for row in holdout_rows}
    if (training_groups & old_test_groups or training_groups & new_test_groups
            or old_test_groups & new_test_groups):
        raise ValueError("Saved training and Test group memberships overlap")
    roles = ["refit_training" if row["group_id"] in training_groups else
             "original_test" if row["group_id"] in old_test_groups else
             "independent_test" if row["group_id"] in new_test_groups else
             "other_groups" for row in rows]
    model_path = output_dir / "saved_models" / run_id / "bundle.json"
    frozen_path = output_dir / "experiments" / run_id / "evaluations" / "independent_test.json"
    protected = [model_path] + ([frozen_path] if frozen_path.exists() else [])
    before = {str(path): sha256_file(path) for path in protected}
    predicted = refit_predictions(bundle, rows)
    actual = targets(rows)
    counts = dict(sorted(Counter(roles).items()))
    scores = {name: {"all_samples": regression_metrics(actual, estimates),
                     "by_membership": {
                         role: regression_metrics(actual[np.array(roles) == role],
                                                  estimates[np.array(roles) == role])
                         for role in counts}}
              for name, estimates in predicted.items()}
    selected = bundle["selected_model"]
    records = [{"observation_id": row["observation_id"], "group_id": row["group_id"],
                "membership": roles[i], "brand": row.get("brand"), "model": row.get("model"),
                "year": row.get("year"), "mileage": row.get("mileage"),
                "actual_price_vnd": actual[i],
                **{name: estimates[i] for name, estimates in predicted.items()},
                "selected_absolute_error_vnd": abs(predicted[selected][i] - actual[i])}
               for i, row in enumerate(rows)]
    after = {str(path): sha256_file(path) for path in protected}
    if before != after:
        raise ValueError("Saved model or frozen Test result changed during scoring")
    summary = {
        "purpose": "all_samples_diagnostics_including_training_not_independent_test",
        "run_id": run_id, "dataset_id": dataset_id,
        "dataset_fingerprint": manifest["fingerprint"],
        "dataset_observations_sha256": sha256_file(dataset_dir / "observations.csv"),
        "selected_model": selected, "n_samples": len(rows),
        "n_groups": len({row["group_id"] for row in rows}),
        "source_input_observations": manifest["input_observations"],
        "source_excluded_observations": manifest["excluded"],
        "membership_counts": counts, "scores": scores,
        "membership_definition": "group_id; a later observation of a training group remains training-related",
        "other_groups_are_not_a_predeclared_fresh_test": True,
        "preprocessing_refitted": False, "model_refitted": False,
        "protected_artifacts_sha256": after,
        "model_and_frozen_test_unchanged": True,
    }
    destination = output_dir / "experiments" / run_id / "diagnostics" / ("all_samples_" + dataset_id)
    destination.mkdir(parents=True, exist_ok=True)
    prediction_path = destination / "predictions.csv"
    atomic_csv(prediction_path, list(records[0]), records)
    with prediction_path.open(encoding="utf-8-sig", newline="") as stream:
        restored = list(csv.DictReader(stream))
    if [row["observation_id"] for row in restored] != row_ids:
        raise ValueError("Exported prediction row membership differs from dataset")
    if regression_metrics(actual, np.array([float(row[selected]) for row in restored])) != scores[selected]["all_samples"]:
        raise ValueError("Exported predictions do not reproduce the summary metrics")
    summary["predictions_sha256"] = sha256_file(prediction_path)
    atomic_json(destination / "report.json", summary)
    return destination, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--dataset-id", required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    args = parser.parse_args()
    destination, summary = report(args.run_id, args.dataset_id, args.data_dir, args.output_dir)
    print(json.dumps({"report_dir": str(destination.resolve()),
                      "n_samples": summary["n_samples"],
                      "membership_counts": summary["membership_counts"],
                      "selected_model": summary["selected_model"],
                      "scores": summary["scores"][summary["selected_model"]],
                      "model_and_frozen_test_unchanged": True}, indent=2))


if __name__ == "__main__":
    main()
