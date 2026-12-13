"""Score prefixes of a saved depth-100 forest after pruning to depths 49..100.

These are pruned versions of one forest, not independently fitted forests at
each depth: random feature draws can differ when a tree is grown with a lower
max_depth.  The retained node value is the mean training target at that node.
"""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset
from car_price_ml.models.serialization import model_from_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts.sweep_forest_100_20261213 import read_prediction
from scripts.sweep_tree_depth_100_20261213 import depth_predictions

SOURCE = Path("reports/forest_depth100_20261213")
OUTPUT = Path("reports/forest_pruned_depths_49_100_20261213")
DEPTHS = np.arange(49, 101)


def save_checkpoint(path, running, metrics, completed):
    temporary = path.with_suffix(".tmp")
    with temporary.open("wb") as stream:
        np.savez_compressed(stream, running=running, metrics=metrics, completed=completed)
    os.replace(temporary, path)


def main(usage_id, resume):
    if OUTPUT.exists() and not resume:
        raise FileExistsError(f"{OUTPUT}; use --resume")
    if resume and not OUTPUT.is_dir():
        raise FileNotFoundError(OUTPUT)
    OUTPUT.mkdir(parents=True, exist_ok=resume)
    status = {"status": "preflight", "completed_trees": 0}
    atomic_json(OUTPUT / "progress.json", status)
    try:
        reference = json.loads((SOURCE / "summary.json").read_text(encoding="utf-8"))
        metadata, bundle, split = load_run(reference["source_run"])
        folder = Path("data/ml") / metadata["dataset_id"]
        dataset = verify_dataset(folder)
        if (dataset["fingerprint"] != reference["dataset_fingerprint"] or
                dataset["fingerprint"] != metadata["dataset_fingerprint"] or
                split["split_id"] != reference["split_id"] or
                source_hash() != reference["source_sha256"]):
            raise ValueError("Dataset, split or source mismatch")
        parts = partition_rows(read_rows(folder / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
        if protected & {row["group_id"] for row in train + val}:
            raise ValueError("Protected group in Train/Validation")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Source Test groups are not fully protected")
        if json.loads((SOURCE / "preprocessing.json").read_text(encoding="utf-8")) != bundle["preprocessing"]:
            raise ValueError("Train-only preprocessing differs from saved source")
        X = Preprocessor.from_dict(bundle["preprocessing"]).transform(val)
        actual = targets(val) / 1e6
        sst = np.sum((actual - actual.mean()) ** 2)
        if sst <= 0:
            raise ValueError("Validation targets have no variance")
        identity = {"dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
                    "split_id": split["split_id"], "source_sha256": source_hash(),
                    "source_summary_sha256": sha256_file(SOURCE / "summary.json"),
                    "script_sha256": sha256_file(Path(__file__)), "seed": reference["seed"],
                    "depths": DEPTHS.tolist(), "validation_samples": len(val), "train_samples": len(train)}
        identity_path = OUTPUT / "identity.json"
        if identity_path.exists() and json.loads(identity_path.read_text(encoding="utf-8")) != identity:
            raise ValueError("Resume identity mismatch")
        atomic_json(identity_path, identity)
        checkpoint = OUTPUT / "checkpoint.npz"
        if checkpoint.exists() and resume:
            with np.load(checkpoint, allow_pickle=False) as saved:
                running, metrics, completed = saved["running"], saved["metrics"], int(saved["completed"])
            if running.shape != (len(val), len(DEPTHS)) or metrics.shape != (100, len(DEPTHS), 3):
                raise ValueError("Invalid checkpoint shape")
        else:
            running = np.zeros((len(val), len(DEPTHS)), dtype=np.float64)
            metrics = np.full((100, len(DEPTHS), 3), np.nan, dtype=np.float64)
            completed = 0
        rng = np.random.default_rng(reference["seed"])
        status.update(status="scoring", completed_trees=completed)
        atomic_json(OUTPUT / "progress.json", status)
        print(f"Preflight OK; scoring pruned depths 49..100; resuming after {completed} trees", flush=True)
        for index in range(1, 101):
            rng.integers(0, len(train), size=len(train))
            seed = int(rng.integers(0, np.iinfo(np.int32).max))
            if index <= completed:
                continue
            original = read_prediction(SOURCE, index, seed)
            if original is None:
                raise ValueError(f"Missing tree {index}")
            payload = json.loads((SOURCE / "trees" / f"tree_{index:03}.json").read_text(encoding="utf-8"))
            tree = model_from_payload(payload)
            predictions = depth_predictions(tree.root, X, 100)[:, DEPTHS - 1]
            if not np.allclose(predictions[:, -1], original, rtol=1e-12, atol=1e-8):
                raise ValueError(f"Depth-100 prediction mismatch for tree {index}")
            running += predictions
            difference = running / index - actual[:, None]
            metrics[index - 1, :, 0] = np.abs(difference).mean(axis=0)
            metrics[index - 1, :, 1] = np.sqrt((difference * difference).mean(axis=0))
            metrics[index - 1, :, 2] = 1.0 - np.sum(difference * difference, axis=0) / sst
            expected = reference["validation_scores"][str(index)]["mae_million_vnd"]
            if not np.isclose(metrics[index - 1, -1, 0], expected, rtol=1e-12, atol=1e-8):
                raise ValueError(f"Forest depth-100 score mismatch at {index} trees")
            if index % 10 == 0 or index == 100:
                save_checkpoint(checkpoint, running, metrics, index)
                column = int(np.argmin(metrics[index - 1, :, 0]))
                status.update(completed_trees=index, best_depth_at_current_trees=int(DEPTHS[column]),
                              best_mae_million=float(metrics[index - 1, column, 0]))
                atomic_json(OUTPUT / "progress.json", status)
                print(f"trees={index}: best pruned depth={DEPTHS[column]}, "
                      f"MAE={metrics[index - 1, column, 0]:.3f}", flush=True)
        values = metrics[:, :, 0]
        n_index, d_index = np.unravel_index(np.argmin(values), values.shape)
        scores = {str(depth): {str(n): {"mae_million_vnd": float(metrics[n-1, j, 0]),
                                       "rmse_million_vnd": float(metrics[n-1, j, 1]),
                                       "r2": float(metrics[n-1, j, 2])}
                               for n in range(1, 101)} for j, depth in enumerate(DEPTHS)}
        summary = {**identity, "usage_id": usage_id, "test_scored": False, "scores": scores,
                   "method": "Post-pruning of already fitted max_depth=100 trees using node target means",
                   "not_equivalent_to_refit": True,
                   "reason": "Random feature draws in depth-limited refits depend on tree growth order",
                   "caveat": "Validation repeatedly used; results are not independent performance estimates.",
                   "best": {"trees": int(n_index + 1), "depth": int(DEPTHS[d_index]),
                            "mae_million_vnd": float(values[n_index, d_index])}}
        atomic_json(OUTPUT / "summary.json", summary)
        status.update(status="complete", best=summary["best"])
        atomic_json(OUTPUT / "progress.json", status)
        print(f"Complete: {summary['best']}", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        atomic_json(OUTPUT / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    main(args.usage_id, args.resume)
