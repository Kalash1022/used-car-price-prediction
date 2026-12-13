"""Compare forest max_depth=100 with depth=49, for 1..100 trees."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gc
import json
from pathlib import Path
import traceback

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts.sweep_forest_100_20261213 import fit_one, read_prediction, save_npy

OUTPUT = Path("reports/forest_depth100_20261213")
SOURCE = "20261211T154918_44c9e632"
REFERENCE = Path("reports/forest_100_20261213/forest_d49_f50_leaf2/summary.json")
PARAMS = {"max_depth": 100, "max_features": 0.5, "min_impurity_decrease": 0.0,
          "min_samples_leaf": 2, "min_samples_split": 2}


def main(usage_id, workers, resume):
    if OUTPUT.exists() and not resume:
        raise FileExistsError(f"{OUTPUT}; use --resume")
    if resume and not OUTPUT.is_dir():
        raise FileNotFoundError(OUTPUT)
    OUTPUT.mkdir(parents=True, exist_ok=resume)
    (OUTPUT / "trees").mkdir(exist_ok=True)
    status = {"status": "preflight", "completed_trees": 0}
    atomic_json(OUTPUT / "progress.json", status)
    try:
        metadata, bundle, split = load_run(SOURCE)
        dataset = verify_dataset(Path("data/ml") / metadata["dataset_id"])
        if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
            raise ValueError("Dataset fingerprint mismatch")
        parts = partition_rows(read_rows(Path("data/ml") / metadata["dataset_id"] / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
        if protected & {r["group_id"] for r in train + val}:
            raise ValueError("Protected group in Train/Validation")
        if not {r["group_id"] for r in parts["test"]}.issubset(protected):
            raise ValueError("Source Test groups are not fully protected")
        prep_state = bundle["preprocessing"]
        prep = Preprocessor(prep_state["min_category_count"], prep_state.get("input_policy")).fit(train)
        if prep.to_dict() != prep_state:
            raise ValueError("Preprocessing differs from Train-only reference")
        reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
        if (reference["dataset_fingerprint"] != dataset["fingerprint"] or reference["split_id"] != split["split_id"]
                or reference["source_sha256"] != source_hash() or reference["seed"] != 42
                or {k: v for k, v in reference["forest_params"].items() if k != "max_depth"}
                != {k: v for k, v in PARAMS.items() if k != "max_depth"}):
            raise ValueError("Depth-49 reference is not directly comparable")
        identity = {"dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
                    "split_id": split["split_id"], "source_sha256": source_hash(),
                    "script_sha256": sha256_file(Path(__file__)), "reference_sha256": sha256_file(REFERENCE),
                    "worker_sha256": sha256_file(Path("scripts/sweep_forest_100_20261213.py")),
                    "params": PARAMS, "seed": 42}
        identity_path = OUTPUT / "identity.json"
        if identity_path.exists() and json.loads(identity_path.read_text(encoding="utf-8")) != identity:
            raise ValueError("Resume identity does not match saved experiment")
        atomic_json(identity_path, identity)
        X, Xval = prep.transform(train), prep.transform(val)
        y, actual = targets(train) / 1e6, targets(val)
        train_count = len(train)
        for filename, array in (("train_features.npy", X), ("train_targets.npy", y),
                                ("validation_features.npy", Xval)):
            save_npy(OUTPUT / filename, array)
        write_json(OUTPUT / "preprocessing.json", prep.to_dict())
        rng = np.random.default_rng(42)
        tasks = []
        for index in range(1, 101):
            indices = rng.integers(0, len(X), size=len(X))
            seed = int(rng.integers(0, np.iinfo(np.int32).max))
            tasks.append((index, indices, seed))
        del X, Xval, y, train, val, parts, bundle
        gc.collect()
        status.update(status="fitting", workers=workers)
        atomic_json(OUTPUT / "progress.json", status)
        print("Preflight OK; comparing depth 100 to 49 on 1..100 trees", flush=True)
        running, scores = np.zeros_like(actual), {}
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for start in range(0, len(tasks), workers):
                batch = tasks[start:start + workers]
                pending = []
                for index, indices, seed in batch:
                    if read_prediction(OUTPUT, index, seed) is None:
                        pending.append(pool.submit(fit_one, index, indices, seed, PARAMS, str(OUTPUT)))
                for future in pending:
                    future.result()
                for index, _, seed in batch:
                    prediction = read_prediction(OUTPUT, index, seed)
                    if prediction is None or prediction.shape != actual.shape or not np.isfinite(prediction).all():
                        raise ValueError(f"Invalid prediction for tree {index}")
                    running += prediction
                    scores[str(index)] = regression_metrics(actual, running * (1e6 / index))
                    best = min(range(1, index + 1), key=lambda i: (scores[str(i)]["mae_vnd"], i))
                    ref = reference["validation_scores"][str(index)]["mae_million_vnd"]
                    status.update(completed_trees=index, best_trees=best,
                                  latest_mae_million=scores[str(index)]["mae_million_vnd"],
                                  best_mae_million=scores[str(best)]["mae_million_vnd"])
                    atomic_json(OUTPUT / "progress.json", status)
                    atomic_json(OUTPUT / "scores.json", scores)
                    print(f"trees={index}: depth100 MAE={scores[str(index)]['mae_million_vnd']:.3f}; "
                          f"depth49 MAE={ref:.3f}; best={best}", flush=True)
        best = min(range(1, 101), key=lambda i: (scores[str(i)]["mae_vnd"], i))
        atomic_json(OUTPUT / "summary.json", {**identity, "source_run": SOURCE, "usage_id": usage_id,
                    "train_samples": train_count, "validation_samples": len(actual), "test_scored": False,
                    "best_trees": best, "validation_scores": scores,
                    "caveat": "Validation used repeatedly; do not treat as independent performance."})
        status.update(status="complete", best_trees=best)
        atomic_json(OUTPUT / "progress.json", status)
        print(f"Complete; depth100 best={best}, MAE={scores[str(best)]['mae_million_vnd']:.3f}", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        atomic_json(OUTPUT / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    main(args.usage_id, args.workers, args.resume)
