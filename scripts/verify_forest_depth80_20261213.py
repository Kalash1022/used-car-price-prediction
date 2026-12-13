"""Reload the selected depth-80 forest one tree at a time and score Validation."""
import argparse
import json
from pathlib import Path

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.serialization import model_from_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts.sweep_forest_100_20261213 import read_prediction

OUTPUT = Path("reports/forest_depth80_refit_20261213")


def main(usage_id):
    summary = json.loads((OUTPUT / "summary.json").read_text(encoding="utf-8"))
    metadata, bundle, split = load_run(summary["source_run"])
    folder = Path("data/ml") / metadata["dataset_id"]
    dataset = verify_dataset(folder)
    if (dataset["fingerprint"] != summary["dataset_fingerprint"] or
            dataset["fingerprint"] != metadata["dataset_fingerprint"] or
            summary["split_id"] != split["split_id"] or summary["source_sha256"] != source_hash()):
        raise ValueError("Dataset, split or source mismatch")
    parts = partition_rows(read_rows(folder / "observations.csv"), split)
    train, val = parts["train"], parts["validation"]
    assert_not_reserved(train + val)
    protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
    if protected & {row["group_id"] for row in train + val}:
        raise ValueError("Protected group in development data")
    if json.loads((OUTPUT / "preprocessing.json").read_text(encoding="utf-8")) != bundle["preprocessing"]:
        raise ValueError("Saved preprocessing differs")
    X = Preprocessor.from_dict(bundle["preprocessing"]).transform(val)
    actual = targets(val)
    running = np.zeros_like(actual)
    rng = np.random.default_rng(summary["seed"])
    best = summary["best_trees"]
    for index in range(1, best + 1):
        rng.integers(0, len(train), size=len(train))
        seed = int(rng.integers(0, np.iinfo(np.int32).max))
        saved = read_prediction(OUTPUT, index, seed)
        if saved is None:
            raise ValueError(f"Missing tree {index}")
        tree = model_from_payload(json.loads((OUTPUT / "trees" / f"tree_{index:03}.json").read_text(encoding="utf-8")))
        actual_prediction = tree.predict(X)
        if not np.allclose(actual_prediction, saved, rtol=1e-12, atol=1e-8):
            raise ValueError(f"Predictions differ for tree {index}")
        running += actual_prediction
        if index % 20 == 0:
            print(f"Verified {index}/{best} trees", flush=True)
    score = regression_metrics(actual, running * (1e6 / best))
    recorded = summary["validation_scores"][str(best)]
    if not np.isclose(score["mae_vnd"], recorded["mae_vnd"], rtol=1e-12, atol=1e-5):
        raise ValueError("Reloaded forest score differs")
    atomic_json(OUTPUT / "verification.json", {"selected_trees": best, "metrics": score,
                "per_tree_predictions_match": True, "dataset_fingerprint": dataset["fingerprint"],
                "split_id": split["split_id"], "test_scored": False,
                "script_sha256": sha256_file(Path(__file__))})
    print(f"Reloaded {best} trees: MAE={score['mae_million_vnd']:.3f} million", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
