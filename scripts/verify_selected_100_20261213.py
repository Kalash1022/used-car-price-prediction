"""Reload selected forest and tree artifacts and reproduce Validation metrics."""
import argparse
import gc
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

SOURCE = "20261211T154918_44c9e632"
FOREST = Path("reports/forest_100_20261213/forest_d49_f50_leaf2")
CHECKPOINT = Path("reports/forest_21_compare_20261213/forest_d49_f50_leaf2/forest_checkpoint.json")
TREE = Path("reports/tree_gain100_depth_1_100_20261213")


def main(usage_id):
    summary = json.loads((FOREST / "summary.json").read_text(encoding="utf-8"))
    tree_summary = json.loads((TREE / "summary.json").read_text(encoding="utf-8"))
    metadata, bundle, split = load_run(SOURCE)
    folder = Path("data/ml") / metadata["dataset_id"]
    dataset = verify_dataset(folder)
    if (dataset["fingerprint"] != summary["dataset_fingerprint"] or
            dataset["fingerprint"] != metadata["dataset_fingerprint"] or
            split["split_id"] != summary["split_id"] or summary["source_sha256"] != source_hash() or
            sha256_file(CHECKPOINT) != summary["checkpoint_sha256"]):
        raise ValueError("Inputs or implementation differ from the completed run")
    parts = partition_rows(read_rows(folder / "observations.csv"), split)
    train, val = parts["train"], parts["validation"]
    assert_not_reserved(train + val)
    protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
    if protected & {row["group_id"] for row in train + val}:
        raise ValueError("Protected group in Train/Validation")
    prep = Preprocessor.from_dict(bundle["preprocessing"])
    if json.loads((FOREST / "preprocessing.json").read_text(encoding="utf-8")) != bundle["preprocessing"]:
        raise ValueError("Saved preprocessing differs")
    Xval, actual = prep.transform(val), targets(val)
    selected = summary["best_trees_by_validation_mae"]
    if selected < 21:
        raise ValueError("This verification expects at least 21 selected trees")
    saved = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
    forest = model_from_payload(saved["model"])
    running = forest.predict(Xval) * 21
    del forest, saved
    gc.collect()
    rng = np.random.default_rng(summary["seed"])
    for index in range(1, selected + 1):
        rng.integers(0, len(train), size=len(train))
        seed = int(rng.integers(0, np.iinfo(np.int32).max))
        if index <= 21:
            continue
        expected = read_prediction(FOREST, index, seed)
        if expected is None:
            raise ValueError(f"Missing tree {index}")
        path = FOREST / "trees" / f"tree_{index:03}.json"
        tree = model_from_payload(json.loads(path.read_text(encoding="utf-8")))
        predictions = tree.predict(Xval)
        if not np.allclose(predictions, expected, rtol=1e-12, atol=1e-8):
            raise ValueError(f"Reloaded tree {index} predicts differently")
        running += predictions
        if index % 10 == 0:
            print(f"Verified through tree {index}/{selected}", flush=True)
    score = regression_metrics(actual, running * (1e6 / selected))
    recorded = summary["validation_scores"][str(selected)]
    if not np.isclose(score["mae_vnd"], recorded["mae_vnd"], rtol=1e-12, atol=1e-5):
        raise ValueError("Reloaded forest score differs")
    tree = model_from_payload(json.loads((TREE / "model_best.json").read_text(encoding="utf-8")))
    tree_score = regression_metrics(actual, tree.predict(Xval) * 1e6)
    tree_depth = tree_summary["best_depth_by_validation_mae"]
    if not np.isclose(tree_score["mae_vnd"], tree_summary["validation_scores"][str(tree_depth)]["mae_vnd"],
                      rtol=1e-12, atol=1e-5):
        raise ValueError("Reloaded selected tree score differs")
    atomic_json(FOREST / "verification.json", {"selected_trees": selected, "forest_metrics": score,
                "selected_tree_depth": tree_depth, "tree_metrics": tree_score,
                "per_tree_predictions_match": True, "test_scored": False,
                "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
                "script_sha256": sha256_file(Path(__file__))})
    print(f"Reloaded forest {selected}: MAE={score['mae_million_vnd']:.3f}; "
          f"tree depth {tree_depth}: MAE={tree_score['mae_million_vnd']:.3f}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
