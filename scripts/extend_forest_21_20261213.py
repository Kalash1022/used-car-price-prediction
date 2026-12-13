"""Continue a previously guarded six-tree forest to 21 trees, with checkpoints."""

import argparse
import csv
import json
from pathlib import Path
import time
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
PREVIOUS_ROOT = Path("reports/tree_forest_configs_20261213")
ROOT = Path("reports/forest_21_compare_20261213")
N_TREES = 21
NAMES = ("forest_d32_f75_leaf2", "forest_d49_f50_leaf2")


def main(name, usage_id, resume=False):
    config = CONFIGS[name]
    output = ROOT / name
    if output.exists() and not resume:
        raise FileExistsError(f"{output}; use --resume for an interrupted configuration")
    if resume and not output.is_dir():
        raise FileNotFoundError(output)
    if (output / "summary.json").exists():
        raise ValueError("This configuration is already complete")
    output.mkdir(parents=True, exist_ok=resume)
    status = {"status": "preflight", "config": name, "completed_trees": 0}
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
            raise ValueError("Train/Validation contains protected groups")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Source Test groups are not fully protected")
        state = bundle["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from the Train-only reference")
        X, Xval = prep.transform(train), prep.transform(val)
        y, actual = targets(train) / 1e6, targets(val)
        old_checkpoint = PREVIOUS_ROOT / name / "forest_checkpoint.json"
        new_checkpoint = output / "forest_checkpoint.json"
        path = new_checkpoint if resume and new_checkpoint.is_file() else old_checkpoint
        saved = json.loads(path.read_text(encoding="utf-8"))
        expected_script = (Path(__file__) if path == new_checkpoint
                           else Path("scripts/compare_tree_forest_configs_20261213.py"))
        if (saved["config"] != config or saved["dataset_fingerprint"] != dataset["fingerprint"]
                or saved["split_id"] != split["split_id"] or saved["script_sha256"] != sha256_file(expected_script)
                or saved["source_sha256"] != source_hash()):
            raise ValueError("Checkpoint config, input or implementation differs")
        forest, scores = model_from_payload(saved["model"]), saved["scores"]
        completed = len(forest.trees)
        if not 6 <= completed <= N_TREES or set(scores) != {str(i) for i in range(1, completed + 1)}:
            raise ValueError("Unexpected checkpoint tree count or scores")
        del saved
        running = forest.predict(Xval) * completed
        restored_score = regression_metrics(actual, running * (1e6 / completed))
        if not np.isclose(restored_score["mae_vnd"], scores[str(completed)]["mae_vnd"], rtol=1e-12, atol=1e-5):
            raise ValueError("Checkpoint predictions disagree with the recorded Validation score")
        rng = np.random.default_rng(config["seed"])
        for _ in range(completed):
            rng.integers(0, len(X), size=len(X))
            rng.integers(0, np.iinfo(np.int32).max)
        started = time.perf_counter()
        status.update(status="fitting", train_samples=len(train), validation_samples=len(val), completed_trees=completed)
        atomic_json(output / "progress.json", status)
        print(f"{name}: preflight OK; continuing from {completed} to {N_TREES} trees", flush=True)
        for index in range(completed + 1, N_TREES + 1):
            indices = rng.integers(0, len(X), size=len(X))
            seed = int(rng.integers(0, np.iinfo(np.int32).max))
            params = {key: value for key, value in forest.params.items() if key not in ("n_estimators", "seed")}
            tree = DecisionTreeRegressor(**params, seed=seed).fit(X[indices], y[indices])
            forest.trees.append(tree)
            running += tree.predict(Xval)
            scores[str(index)] = regression_metrics(actual, running * (1e6 / index))
            status.update(completed_trees=index, elapsed_seconds=time.perf_counter() - started,
                          latest_mae_million=scores[str(index)]["mae_million_vnd"])
            atomic_json(output / "progress.json", status)
            print(f"{name}: trees={index}, MAE={scores[str(index)]['mae_million_vnd']:.3f} million", flush=True)
            if index % 3 == 0 or index == N_TREES:
                forest.params["n_estimators"] = index
                atomic_json(new_checkpoint, {"config": config, "dataset_fingerprint": dataset["fingerprint"],
                                             "split_id": split["split_id"], "script_sha256": sha256_file(Path(__file__)),
                                             "source_sha256": source_hash(), "scores": scores,
                                             "model": model_payload(forest)})
                status["checkpoint_trees"] = index
                atomic_json(output / "progress.json", status)
        best = min(range(1, N_TREES + 1), key=lambda index: (scores[str(index)]["mae_vnd"], index))
        forest.trees = forest.trees[:best]
        forest.params["n_estimators"] = best
        estimate = forest.predict(Xval) * 1e6
        selected_score = regression_metrics(actual, estimate)
        if not np.isclose(selected_score["mae_vnd"], scores[str(best)]["mae_vnd"], rtol=1e-12, atol=1e-5):
            raise ValueError("Selected forest differs from the stored Validation score")
        atomic_json(output / "model.json", model_payload(forest))
        write_json(output / "preprocessing.json", prep.to_dict())
        with (output / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", "prediction_vnd"])
            writer.writerows((row["observation_id"], float(actual_i), float(pred))
                             for row, actual_i, pred in zip(val, actual, estimate))
        summary = {"config_name": name, "config": config, "source_run": SOURCE,
                   "dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
                   "split_id": split["split_id"], "usage_id": usage_id, "train_samples": len(train),
                   "validation_samples": len(val), "validation_scores": scores, "selected": str(best),
                   "trees_fitted": N_TREES, "test_scored": False, "preprocessing_fit_partition": "train",
                   "caveat": "Validation was repeatedly used for tuning; performance is not independent.",
                   "original_checkpoint_sha256": sha256_file(old_checkpoint),
                   "source_sha256": source_hash(), "script_sha256": sha256_file(Path(__file__))}
        atomic_json(output / "summary.json", summary)
        status.update(status="complete", selected=str(best), mae_million=selected_score["mae_million_vnd"])
        atomic_json(output / "progress.json", status)
        print(f"{name}: complete; selected={best}, MAE={selected_score['mae_million_vnd']:.3f} million", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        atomic_json(output / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, choices=NAMES)
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    main(args.config, args.usage_id, args.resume)
