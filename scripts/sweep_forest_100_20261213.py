"""Resume a guarded 21-tree forest and score every prefix through 100 trees.

Trees and their Validation predictions are stored separately, so neither the
coordinator nor a worker has to keep the whole 100-tree forest in memory.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gc
import json
import os
from pathlib import Path
import traceback

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts.compare_tree_forest_configs_20261213 import CONFIGS

SOURCE = "20261211T154918_44c9e632"
ROOT = Path("reports/forest_100_20261213")
NAMES = ("forest_d32_f75_leaf2", "forest_d49_f50_leaf2")


def save_npy(path, array):
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("wb") as stream:
        np.save(stream, array, allow_pickle=False)
    os.replace(temporary, path)


def fit_one(index, indices, seed, params, output):
    output = Path(output)
    X = np.load(output / "train_features.npy", mmap_mode="r", allow_pickle=False)
    y = np.load(output / "train_targets.npy", mmap_mode="r", allow_pickle=False)
    val = np.load(output / "validation_features.npy", mmap_mode="r", allow_pickle=False)
    tree = DecisionTreeRegressor(**params, seed=seed).fit(X[indices], y[indices])
    prediction = tree.predict(val)
    model_path = output / "trees" / f"tree_{index:03}.json"
    prediction_path = output / "trees" / f"prediction_{index:03}.npy"
    atomic_json(model_path, model_payload(tree))
    save_npy(prediction_path, prediction)
    atomic_json(output / "trees" / f"tree_{index:03}.meta.json",
                {"index": index, "seed": seed, "model_sha256": sha256_file(model_path),
                 "prediction_sha256": sha256_file(prediction_path)})
    return index


def read_prediction(output, index, seed):
    meta_path = output / "trees" / f"tree_{index:03}.meta.json"
    if not meta_path.exists():
        return None
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    model_path = output / "trees" / f"tree_{index:03}.json"
    prediction_path = output / "trees" / f"prediction_{index:03}.npy"
    if (meta["index"] != index or meta["seed"] != seed or
            meta["model_sha256"] != sha256_file(model_path) or
            meta["prediction_sha256"] != sha256_file(prediction_path)):
        raise ValueError(f"Tree artifact {index} failed integrity checks")
    return np.load(prediction_path, allow_pickle=False)


def main(name, usage_id, workers, resume):
    output = ROOT / name
    if output.exists() and not resume:
        raise FileExistsError(f"{output}; use --resume")
    if resume and not output.is_dir():
        raise FileNotFoundError(output)
    output.mkdir(parents=True, exist_ok=resume)
    (output / "trees").mkdir(exist_ok=True)
    status = {"status": "preflight", "config": name}
    atomic_json(output / "progress.json", status)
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
            raise ValueError("Protected group in Train/Validation")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Source Test groups are not fully protected")
        state = bundle["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from Train-only reference")
        train_samples = len(train)
        X, Xval = prep.transform(train), prep.transform(val)
        y, actual = targets(train) / 1e6, targets(val)
        checkpoint = Path("reports/forest_21_compare_20261213") / name / "forest_checkpoint.json"
        saved = json.loads(checkpoint.read_text(encoding="utf-8"))
        if (saved["config"] != CONFIGS[name] or saved["dataset_fingerprint"] != dataset["fingerprint"] or
            saved["split_id"] != split["split_id"] or saved["source_sha256"] != source_hash() or
            saved["script_sha256"] != sha256_file(Path("scripts/extend_forest_21_20261213.py"))):
            raise ValueError("Original forest checkpoint differs from current inputs or source")
        identity = {"config": name, "checkpoint_sha256": sha256_file(checkpoint),
                    "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
                    "source_sha256": source_hash(), "script_sha256": sha256_file(Path(__file__))}
        identity_path = output / "identity.json"
        if identity_path.exists() and json.loads(identity_path.read_text(encoding="utf-8")) != identity:
            raise ValueError("Resume identity does not match saved experiment")
        atomic_json(identity_path, identity)
        forest = model_from_payload(saved["model"])
        if len(forest.trees) != 21:
            raise ValueError("Expected 21-tree checkpoint")
        scores = saved["scores"]
        running = forest.predict(Xval) * 21
        current = regression_metrics(actual, running * (1e6 / 21))
        if not np.isclose(current["mae_vnd"], scores["21"]["mae_vnd"], rtol=1e-12, atol=1e-5):
            raise ValueError("21-tree checkpoint score differs")
        params = {k: v for k, v in forest.params.items() if k not in ("n_estimators", "seed")}
        seed0 = forest.params["seed"]
        del forest, saved
        for path, array in (("train_features.npy", X), ("train_targets.npy", y),
                            ("validation_features.npy", Xval)):
            save_npy(output / path, array)
        write_json(output / "preprocessing.json", prep.to_dict())
        rng = np.random.default_rng(seed0)
        tasks = []
        for index in range(1, 101):
            indices = rng.integers(0, len(X), size=len(X))
            seed = int(rng.integers(0, np.iinfo(np.int32).max))
            if index > 21:
                tasks.append((index, indices, seed))
        del X, Xval, y, train, val, parts, bundle
        gc.collect()
        status.update(status="fitting", completed_trees=21, workers=workers)
        atomic_json(output / "progress.json", status)
        print(f"{name}: preflight OK, resuming 21 to 100 trees with {workers} worker(s)", flush=True)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            # Submit at most one small batch: interruption leaves complete per-tree artifacts.
            for start in range(0, len(tasks), workers):
                batch = tasks[start:start + workers]
                pending = []
                for index, indices, seed in batch:
                    if read_prediction(output, index, seed) is None:
                        pending.append(pool.submit(fit_one, index, indices, seed, params, str(output)))
                for future in pending:
                    future.result()
                for index, _, seed in batch:
                    pred = read_prediction(output, index, seed)
                    if pred is None or pred.shape != actual.shape or not np.isfinite(pred).all():
                        raise ValueError(f"Invalid prediction for tree {index}")
                    running += pred
                    scores[str(index)] = regression_metrics(actual, running * (1e6 / index))
                    best = min(range(1, index + 1), key=lambda i: (scores[str(i)]["mae_vnd"], i))
                    status.update(completed_trees=index, latest_mae_million=scores[str(index)]["mae_million_vnd"],
                                  best_trees=best, best_mae_million=scores[str(best)]["mae_million_vnd"])
                    atomic_json(output / "progress.json", status)
                    atomic_json(output / "scores.json", scores)
                    print(f"{name}: trees={index}, MAE={scores[str(index)]['mae_million_vnd']:.3f}, "
                          f"best={best}", flush=True)
        best = min(range(1, 101), key=lambda i: (scores[str(i)]["mae_vnd"], i))
        atomic_json(output / "summary.json", {**identity, "usage_id": usage_id, "source_run": SOURCE,
                    "dataset_id": metadata["dataset_id"], "train_samples": train_samples,
                    "validation_samples": len(actual), "forest_params": params, "seed": seed0,
                    "trees_scored": list(range(1, 101)), "best_trees_by_validation_mae": best,
                    "validation_scores": scores, "test_scored": False,
                    "model_storage": "First 21 trees in checkpoint; later trees in trees/ individually",
                    "caveat": "Validation reused repeatedly; selection is not an independent estimate."})
        status.update(status="complete", selected=best)
        atomic_json(output / "progress.json", status)
        print(f"Complete: best={best}, MAE={scores[str(best)]['mae_million_vnd']:.3f} million", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        atomic_json(output / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", choices=NAMES, required=True)
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    main(args.config, args.usage_id, args.workers, args.resume)
