"""Sweep tree depth 1..100 using a deterministic full-depth CART prefix."""

import argparse
import copy
import csv
import json
from pathlib import Path
import time
import traceback

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.serialization import model_payload
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage

SOURCE = "20261211T154918_44c9e632"
OUTPUT = Path("reports/tree_gain100_depth_1_100_20261213")
REFERENCES = {49: Path("reports/tree_forest_configs_20261213/tree_d49_leaf2_gain100/validation_predictions.csv")}


def depth_predictions(root, matrix, maximum):
    """Each node stores its mean, so truncating at depth d yields the d-tree prediction."""
    result = np.empty((len(matrix), maximum), dtype=np.float64)
    for index, row in enumerate(matrix):
        node, depth = root, 0
        while depth < maximum and "feature" in node:
            node = node["left"] if row[node["feature"]] <= node["threshold"] else node["right"]
            depth += 1
            result[index, depth - 1] = node["value"]
        result[index, depth:] = node["value"]
    return result


def pruned(node, depth, maximum):
    if depth >= maximum or "feature" not in node:
        return {"value": node["value"], "n_samples": node["n_samples"]}
    return {**{key: value for key, value in node.items() if key not in ("left", "right")},
            "left": pruned(node["left"], depth + 1, maximum),
            "right": pruned(node["right"], depth + 1, maximum)}


def actual_depth(node):
    return 0 if "feature" not in node else 1 + max(actual_depth(node["left"]), actual_depth(node["right"]))


def main(usage_id):
    OUTPUT.mkdir(parents=True, exist_ok=False)
    status = {"status": "preflight"}
    atomic_json(OUTPUT / "progress.json", status)
    try:
        metadata, bundle, split = load_run(SOURCE)
        folder = Path("data/ml") / metadata["dataset_id"]
        dataset = verify_dataset(folder)
        if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
            raise ValueError("Dataset fingerprint mismatch")
        parts = partition_rows(read_rows(folder / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
        if protected & {row["group_id"] for row in train + val}:
            raise ValueError("Protected group in development")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Source Test groups are not fully protected")
        state = bundle["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from Train-only reference")
        X, Xval = prep.transform(train), prep.transform(val)
        y, actual = targets(train) / 1e6, targets(val)
        tree = DecisionTreeRegressor(max_depth=100, min_samples_leaf=2, min_impurity_decrease=100.0, seed=42)
        status.update(status="fitting", train_samples=len(train), validation_samples=len(val))
        atomic_json(OUTPUT / "progress.json", status)
        started = time.perf_counter()
        print("Preflight OK; fitting deterministic tree to max_depth=100", flush=True)
        tree.fit(X, y)
        predictions = depth_predictions(tree.root, Xval, 100) * 1e6
        for depth, path in REFERENCES.items():
            reference = {row["observation_id"]: row for row in read_rows(path)}
            if set(reference) != {row["observation_id"] for row in val}:
                raise ValueError(f"Reference IDs differ at depth {depth}")
            expected = np.asarray([float(reference[row["observation_id"]]["prediction_vnd"]) for row in val])
            if not np.allclose(predictions[:, depth - 1], expected, rtol=1e-12, atol=1e-5):
                raise ValueError(f"Depth {depth} prefix differs from its independently fitted tree")
        scores = {str(depth): regression_metrics(actual, predictions[:, depth - 1]) for depth in range(1, 101)}
        best = min(range(1, 101), key=lambda depth: (scores[str(depth)]["mae_vnd"], depth))
        best_model = copy.deepcopy(tree)
        best_model.root = pruned(tree.root, 0, best)
        best_model.params["max_depth"] = best
        if not np.allclose(best_model.predict(Xval) * 1e6, predictions[:, best - 1], rtol=1e-12, atol=1e-5):
            raise ValueError("Pruned selected model differs from depth predictions")
        atomic_json(OUTPUT / "model_depth100.json", model_payload(tree))
        atomic_json(OUTPUT / "model_best.json", model_payload(best_model))
        write_json(OUTPUT / "preprocessing.json", prep.to_dict())
        with (OUTPUT / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", *(f"depth_{depth}" for depth in range(1, 101))])
            for i, row in enumerate(val):
                writer.writerow([row["observation_id"], float(actual[i]), *map(float, predictions[i])])
        summary = {"source_run": SOURCE, "dataset_id": metadata["dataset_id"],
                   "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"], "usage_id": usage_id,
                   "train_samples": len(train), "validation_samples": len(val), "test_scored": False,
                   "config": {"min_samples_leaf": 2, "min_impurity_decrease": 100.0,
                              "max_features": None, "seed": 42}, "depths": list(range(1, 101)),
                   "method": "One deterministic full-depth CART; use stored node means as depth-limited predictions",
                   "independently_fitted_reference_depths": [49], "actual_depth": actual_depth(tree.root),
                   "best_depth_by_validation_mae": best, "validation_scores": scores,
                   "elapsed_seconds": time.perf_counter() - started,
                   "caveat": "Validation reused repeatedly; selected depth is not an independent result.",
                   "source_sha256": source_hash(), "script_sha256": sha256_file(Path(__file__))}
        atomic_json(OUTPUT / "summary.json", summary)
        status.update(status="complete", best_depth=best, actual_depth=summary["actual_depth"],
                      mae_million=scores[str(best)]["mae_million_vnd"])
        atomic_json(OUTPUT / "progress.json", status)
        print(f"Complete; actual_depth={summary['actual_depth']}, best={best}, "
              f"MAE={scores[str(best)]['mae_million_vnd']:.3f} million", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        atomic_json(OUTPUT / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
