"""Fit one tree stopping configuration on a guarded development split."""

import argparse
import csv
from pathlib import Path
import time
import traceback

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


def main(usage_id, leaf, gain):
    if leaf not in (1, 2) or gain not in (0.0, 25.0, 100.0):
        raise ValueError("Supported leaf values: 1, 2; gain values: 0, 25, 100")
    output = Path(f"reports/tree_leaf{leaf}_gain{gain:g}_20261213")
    output.mkdir(parents=True, exist_ok=False)
    status = {"status": "preflight"}
    write_json(output / "progress.json", status)
    try:
        metadata, source, split = load_run(SOURCE)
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
            raise ValueError("Source Test not fully protected")
        state = source["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from reference")
        X, Xval = prep.transform(train), prep.transform(val)
        actual = targets(val)
        tree = DecisionTreeRegressor(max_depth=49, min_samples_leaf=leaf, min_impurity_decrease=gain, seed=42)
        status.update(status="fitting", train_samples=len(train), validation_samples=len(val))
        write_json(output / "progress.json", status)
        print(f"Preflight OK; leaf={leaf}, gain={gain}", flush=True)
        start = time.perf_counter()
        tree.fit(X, targets(train) / 1e6)
        estimate = tree.predict(Xval) * 1e6
        score = regression_metrics(actual, estimate)
        write_json(output / "model.json", model_payload(tree))
        write_json(output / "preprocessing.json", prep.to_dict())
        with (output / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", "prediction_vnd"])
            writer.writerows((row["observation_id"], float(y), float(pred)) for row, y, pred in zip(val, actual, estimate))
        summary = {"source_run": SOURCE, "dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
                   "split_id": split["split_id"], "usage_id": usage_id, "train_samples": len(train),
                   "validation_samples": len(val), "params": tree.params, "validation": score,
                   "elapsed_seconds": time.perf_counter() - start, "test_scored": False,
                   "caveat": "Validation reused; no independent generalization claim.",
                   "script_sha256": sha256_file(Path(__file__)), "source_sha256": source_hash()}
        write_json(output / "summary.json", summary)
        status.update(status="complete", mae_million_vnd=score["mae_million_vnd"])
        write_json(output / "progress.json", status)
        print(f"Complete: leaf={leaf}, gain={gain}, MAE={score['mae_million_vnd']:.3f} million", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        write_json(output / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--leaf", type=int, required=True)
    parser.add_argument("--gain", type=float, required=True)
    options = parser.parse_args()
    main(options.usage_id, options.leaf, options.gain)
