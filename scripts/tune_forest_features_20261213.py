"""Compare a forest feature fraction on the protected development split."""

import argparse
import csv
from pathlib import Path
import time
import traceback

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.forest import RandomForestRegressor
from car_price_ml.models.serialization import model_payload
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage

SOURCE_RUN = "20261211T154918_44c9e632"


def main(usage_id, fraction, count):
    if fraction not in (0.25, 0.5) or count not in (5, 10, 20):
        raise ValueError("Supported fractions: 0.25, 0.5; tree counts: 5, 10, 20")
    output = Path(f"reports/forest_features_{int(fraction * 100)}_{count}_20261213")
    output.mkdir(parents=True, exist_ok=False)
    progress = {"status": "preflight", "trees_completed": 0}
    write_json(output / "progress.json", progress)
    try:
        metadata, bundle, split = load_run(SOURCE_RUN)
        folder = Path("data/ml") / metadata["dataset_id"]
        dataset = verify_dataset(folder)
        if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
            raise ValueError("Dataset fingerprint mismatch")
        parts = partition_rows(read_rows(folder / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
        if protected & {row["group_id"] for row in train + val}:
            raise ValueError("Train or Validation overlaps protected groups")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Some source Test groups are not protected")
        state = bundle["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from the Train-only source")
        X, Xval = prep.transform(train), prep.transform(val)
        y, yval = targets(train) / 1e6, targets(val)
        forest = RandomForestRegressor(n_estimators=count, max_depth=32, min_samples_leaf=2,
                                       max_features=fraction, seed=42)
        forest.n_features = X.shape[1]
        rng = np.random.default_rng(42)
        running = np.zeros(len(val))
        scores, predictions = {}, {}
        start = time.perf_counter()
        progress.update(status="fitting", train_samples=len(train), validation_samples=len(val))
        write_json(output / "progress.json", progress)
        print(f"Preflight OK; max_features={fraction}, trees={count}", flush=True)
        for index in range(1, count + 1):
            indices = rng.integers(0, len(X), size=len(X))
            tree_seed = int(rng.integers(0, np.iinfo(np.int32).max))
            tree_params = {key: value for key, value in forest.params.items() if key not in ("n_estimators", "seed")}
            tree = DecisionTreeRegressor(**tree_params, seed=tree_seed).fit(X[indices], y[indices])
            forest.trees.append(tree)
            running += tree.predict(Xval)
            estimate = running.copy() * (1e6 / index)
            predictions[str(index)] = estimate
            scores[str(index)] = regression_metrics(yval, estimate)
            progress.update(trees_completed=index, elapsed_seconds=time.perf_counter() - start,
                            latest_validation_mae_million=scores[str(index)]["mae_million_vnd"])
            write_json(output / "progress.json", progress)
            print(f"trees={index} validation_mae_million={scores[str(index)]['mae_million_vnd']:.3f}", flush=True)
        best = min(range(1, count + 1), key=lambda i: (scores[str(i)]["mae_vnd"], i))
        forest.trees = forest.trees[:best]
        forest.params["n_estimators"] = best
        write_json(output / "forest_best.json", model_payload(forest))
        write_json(output / "preprocessing.json", prep.to_dict())
        with (output / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", *predictions])
            for index, row in enumerate(val):
                writer.writerow([row["observation_id"], float(yval[index]),
                                 *(float(values[index]) for values in predictions.values())])
        summary = {"source_run": SOURCE_RUN, "dataset_id": metadata["dataset_id"],
                   "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
                   "usage_id": usage_id, "train_samples": len(train), "validation_samples": len(val),
                   "feature_fraction": fraction, "max_trees": count, "tree_depth": 32,
                   "min_samples_leaf": 2, "seed": 42, "metrics_by_trees": scores,
                   "best_trees_on_validation": best, "test_scored": False,
                   "caveat": "Repeated Validation; no independent generalization claim.",
                   "script_sha256": sha256_file(Path(__file__)), "source_sha256": source_hash()}
        write_json(output / "summary.json", summary)
        progress.update(status="complete", best_trees=best)
        write_json(output / "progress.json", progress)
        print(f"Complete: best_trees={best}", flush=True)
    except Exception as exc:
        progress.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        write_json(output / "progress.json", progress)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--fraction", type=float, required=True)
    parser.add_argument("--trees", type=int, default=10)
    options = parser.parse_args()
    main(options.usage_id, options.fraction, options.trees)
