"""Compare tree and forest configurations on the existing development split."""

import argparse
import csv
import json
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
REFERENCE = Path("reports/tree_depth_step1_46_60_20261212/depth_49/validation_predictions.csv")
OUTPUT = Path("reports/tree_forest_optimization_20261213")
FOREST_COUNTS = (3, 5, 10, 20)


def main(usage_id):
    OUTPUT.mkdir(parents=True, exist_ok=False)
    progress = {"status": "preflight", "completed": []}
    write_json(OUTPUT / "progress.json", progress)
    try:
        metadata, bundle, split = load_run(SOURCE_RUN)
        dataset = verify_dataset(Path("data/ml") / metadata["dataset_id"])
        if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
            raise ValueError("Dataset fingerprint mismatch")
        parts = partition_rows(read_rows(Path("data/ml") / metadata["dataset_id"] / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        usage = check_usage(usage_id, metadata["dataset_id"], "development")
        protected = set(usage["blocked_groups"])
        if protected & {row["group_id"] for row in train + val}:
            raise ValueError("Train or Validation overlaps protected groups")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Some source Test groups are not protected")
        state = bundle["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Train preprocessing does not match the source run")
        x_train, x_val = prep.transform(train), prep.transform(val)
        y_train, y_val = targets(train) / 1e6, targets(val)
        reference = {row["observation_id"]: row for row in read_rows(REFERENCE)}
        if len(reference) != len(val) or set(reference) != {row["observation_id"] for row in val}:
            raise ValueError("Reference Validation IDs differ")
        if any(float(reference[row["observation_id"]]["actual_vnd"]) != actual for row, actual in zip(val, y_val)):
            raise ValueError("Reference Validation targets differ")
        predictions = {"tree_depth49_leaf2_reference": np.array(
            [float(reference[row["observation_id"]]["predicted_vnd"]) for row in val])}
        metrics = {name: {"validation": regression_metrics(y_val, pred), "reference_only": True}
                   for name, pred in predictions.items()}
        progress.update(status="fitting", train_samples=len(train), validation_samples=len(val))
        write_json(OUTPUT / "progress.json", progress)
        print(f"Preflight OK: Train={len(train)}, Validation={len(val)}", flush=True)

        started = time.perf_counter()
        tree = DecisionTreeRegressor(max_depth=49, min_samples_leaf=5, seed=42).fit(x_train, y_train)
        pred = tree.predict(x_val) * 1e6
        name = "tree_depth49_leaf5"
        predictions[name] = pred
        metrics[name] = {"params": tree.params, "validation": regression_metrics(y_val, pred),
                         "fit_and_predict_seconds": time.perf_counter() - started}
        write_json(OUTPUT / (name + ".json"), model_payload(tree))
        del tree
        progress["completed"].append(name)
        write_json(OUTPUT / "progress.json", progress)
        print(f"{name}: MAE={metrics[name]['validation']['mae_million_vnd']:.3f} million VND", flush=True)

        forest = RandomForestRegressor(n_estimators=FOREST_COUNTS[-1], max_depth=32,
                                       min_samples_leaf=2, max_features="sqrt", seed=42)
        forest.n_features = x_train.shape[1]
        rng = np.random.default_rng(forest.params["seed"])
        running = np.zeros(len(val), dtype=np.float64)
        started = time.perf_counter()
        for index in range(1, FOREST_COUNTS[-1] + 1):
            indices = rng.integers(0, len(x_train), size=len(x_train))
            tree_seed = int(rng.integers(0, np.iinfo(np.int32).max))
            params = {key: value for key, value in forest.params.items() if key not in ("n_estimators", "seed")}
            tree = DecisionTreeRegressor(**params, seed=tree_seed).fit(x_train[indices], y_train[indices])
            forest.trees.append(tree)
            running += tree.predict(x_val)
            if index in FOREST_COUNTS:
                name = f"forest_{index}_depth32_leaf2_sqrt"
                predictions[name] = running.copy() / index * 1e6
                metrics[name] = {"params": {**forest.params, "n_estimators": index},
                                 "validation": regression_metrics(y_val, predictions[name]),
                                 "elapsed_seconds": time.perf_counter() - started}
                progress["completed"].append(name)
                write_json(OUTPUT / "progress.json", progress)
                print(f"{name}: MAE={metrics[name]['validation']['mae_million_vnd']:.3f} million VND", flush=True)

        forest_names = [name for name in metrics if name.startswith("forest_")]
        best_forest = min(forest_names, key=lambda name: (metrics[name]["validation"]["mae_vnd"], name))
        n_best = metrics[best_forest]["params"]["n_estimators"]
        forest.trees = forest.trees[:n_best]
        forest.params["n_estimators"] = n_best
        write_json(OUTPUT / "forest_best.json", model_payload(forest))
        write_json(OUTPUT / "preprocessing.json", prep.to_dict())
        with (OUTPUT / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", *predictions])
            for i, row in enumerate(val):
                writer.writerow([row["observation_id"], float(y_val[i]), *(float(p[i]) for p in predictions.values())])
        summary = {"dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
                   "split_id": split["split_id"], "source_run": SOURCE_RUN, "usage_id": usage_id,
                   "train_samples": len(train), "validation_samples": len(val), "test_scored": False,
                   "preprocessing": "fit on Train, matches source run", "models": metrics,
                   "best_forest_by_validation_mae": best_forest,
                   "caveat": "Validation was used repeatedly; no independent generalization claim.",
                   "numpy_version": np.__version__, "source_sha256": source_hash(),
                   "script_sha256": sha256_file(Path(__file__))}
        write_json(OUTPUT / "summary.json", summary)
        progress["status"] = "complete"
        write_json(OUTPUT / "progress.json", progress)
        print(f"Complete; best forest: {best_forest}", flush=True)
    except Exception as exc:
        progress.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        write_json(OUTPUT / "progress.json", progress)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
