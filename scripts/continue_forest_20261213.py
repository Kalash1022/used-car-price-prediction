"""Continue the 50% feature forest until a validation plateau or a fixed cap."""

import argparse
import csv
import json
from pathlib import Path
import time
import traceback

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage

SOURCE = "20261211T154918_44c9e632"
PREVIOUS = Path("reports/forest_features_50_10_20261213")
OUTPUT = Path("reports/forest_features_50_continued_20261213")
MAX_TREES = 25
TOLERANCE = 0.005
WINDOW = 3


def main(usage_id):
    OUTPUT.mkdir(parents=True, exist_ok=False)
    status = {"status": "preflight", "trees_completed": 0}
    write_json(OUTPUT / "progress.json", status)
    try:
        previous = json.loads((PREVIOUS / "summary.json").read_text(encoding="utf-8"))
        if previous["best_trees_on_validation"] != 10:
            raise ValueError("The saved forest does not contain the ten-tree continuation state")
        metadata, source, split = load_run(SOURCE)
        folder = Path("data/ml") / metadata["dataset_id"]
        dataset = verify_dataset(folder)
        if (dataset["fingerprint"] != metadata["dataset_fingerprint"]
                or previous["dataset_fingerprint"] != dataset["fingerprint"] or previous["split_id"] != split["split_id"]):
            raise ValueError("Dataset/split does not match saved forest")
        parts = partition_rows(read_rows(folder / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
        if protected & {row["group_id"] for row in train + val}:
            raise ValueError("Protected group in development")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Source Test not fully protected")
        state = source["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from source")
        X, Xval = prep.transform(train), prep.transform(val)
        y, actual = targets(train) / 1e6, targets(val)
        forest = model_from_payload(json.loads((PREVIOUS / "forest_best.json").read_text(encoding="utf-8")))
        if forest.params["n_estimators"] != 10 or forest.params["max_features"] != 0.5:
            raise ValueError("Unexpected starting forest")
        reference = {row["observation_id"]: row for row in read_rows(PREVIOUS / "validation_predictions.csv")}
        if set(reference) != {row["observation_id"] for row in val}:
            raise ValueError("Previous Validation identifiers differ")
        baseline = forest.predict(Xval) * 1e6
        expected = np.asarray([float(reference[row["observation_id"]]["10"]) for row in val])
        if not np.allclose(baseline, expected, rtol=1e-12, atol=1e-5):
            raise ValueError("Loaded forest differs from the ten-tree report")
        rng = np.random.default_rng(forest.params["seed"])
        for _ in range(10):
            rng.integers(0, len(X), size=len(X))
            rng.integers(0, np.iinfo(np.int32).max)
        running = baseline * 10 / 1e6
        scores = dict(previous["metrics_by_trees"])
        estimates = {"10": baseline}
        start = time.perf_counter()
        status.update(status="fitting", trees_completed=10, train_samples=len(train), validation_samples=len(val))
        write_json(OUTPUT / "progress.json", status)
        print("Preflight OK; resuming forest after 10 trees", flush=True)
        plateau, reason = False, "max_trees"
        for index in range(11, MAX_TREES + 1):
            indices = rng.integers(0, len(X), size=len(X))
            tree_seed = int(rng.integers(0, np.iinfo(np.int32).max))
            params = {key: value for key, value in forest.params.items() if key not in ("n_estimators", "seed")}
            tree = DecisionTreeRegressor(**params, seed=tree_seed).fit(X[indices], y[indices])
            forest.trees.append(tree)
            running += tree.predict(Xval)
            estimate = running.copy() * (1e6 / index)
            estimates[str(index)] = estimate
            scores[str(index)] = regression_metrics(actual, estimate)
            changes = [abs(scores[str(n)]["mae_vnd"] - scores[str(n - 1)]["mae_vnd"]) / scores[str(n - 1)]["mae_vnd"]
                       for n in range(index - WINDOW + 1, index + 1)]
            plateau = all(change < TOLERANCE for change in changes)
            status.update(trees_completed=index, elapsed_seconds=time.perf_counter() - start,
                          latest_validation_mae_million=scores[str(index)]["mae_million_vnd"],
                          last_relative_changes=changes, plateau=plateau)
            write_json(OUTPUT / "progress.json", status)
            print(f"trees={index} MAE={scores[str(index)]['mae_million_vnd']:.3f} million; plateau={plateau}", flush=True)
            if plateau:
                reason = "validation_mae_plateau"
                break
        best = min(range(1, index + 1), key=lambda i: (scores[str(i)]["mae_vnd"], i))
        if best < 10:
            raise ValueError("Continuation selection unexpectedly precedes the saved forest")
        forest.trees = forest.trees[:best]
        forest.params["n_estimators"] = best
        write_json(OUTPUT / "forest_best.json", model_payload(forest))
        write_json(OUTPUT / "preprocessing.json", prep.to_dict())
        with (OUTPUT / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", *estimates])
            for i, row in enumerate(val):
                writer.writerow([row["observation_id"], float(actual[i]), *(float(pred[i]) for pred in estimates.values())])
        summary = {"source_run": SOURCE, "dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
                   "split_id": split["split_id"], "usage_id": usage_id, "train_samples": len(train),
                   "validation_samples": len(val), "feature_fraction": 0.5, "tree_depth": 32,
                   "min_samples_leaf": 2, "seed": 42, "metrics_by_trees": scores,
                   "best_trees_on_validation": best, "trees_fitted": index, "stop_reason": reason,
                   "plateau_rule": "absolute relative change of Validation MAE <0.5% for 3 consecutive additions",
                   "max_trees": MAX_TREES, "test_scored": False,
                   "caveat": "Validation plateau is heuristic, not proof of generalization or mathematical convergence.",
                   "previous_report_sha256": sha256_file(PREVIOUS / "summary.json"),
                   "script_sha256": sha256_file(Path(__file__)), "source_sha256": source_hash()}
        write_json(OUTPUT / "summary.json", summary)
        status.update(status="complete", best_trees=best, stop_reason=reason)
        write_json(OUTPUT / "progress.json", status)
        print(f"Complete: stop={reason}, fitted={index}, best={best}", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        write_json(OUTPUT / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
