"""Compare fixed CART/forest configurations on a guarded Train/Validation split."""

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
from car_price_ml.models.forest import RandomForestRegressor
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage

SOURCE = "20261211T154918_44c9e632"
ROOT = Path("reports/tree_forest_configs_20261213")
CONFIGS = {
    "tree_d49_leaf3": {"kind": "decision_tree", "max_depth": 49, "min_samples_leaf": 3,
                       "min_impurity_decrease": 0.0, "max_features": None, "seed": 42},
    "tree_d60_leaf2_gain25": {"kind": "decision_tree", "max_depth": 60, "min_samples_leaf": 2,
                              "min_impurity_decrease": 25.0, "max_features": None, "seed": 42},
    "forest_d32_f75_leaf2": {"kind": "random_forest", "n_estimators": 6, "max_depth": 32,
                              "min_samples_leaf": 2, "max_features": 0.75, "seed": 42},
    "forest_d49_f50_leaf2": {"kind": "random_forest", "n_estimators": 6, "max_depth": 49,
                              "min_samples_leaf": 2, "max_features": 0.5, "seed": 42},
}


def main(name, usage_id, resume=False):
    config = CONFIGS[name]
    output = ROOT / name
    if output.exists() and not resume:
        raise FileExistsError(f"{output}; use --resume only for an interrupted configuration")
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
        started = time.perf_counter()
        status.update(status="fitting", train_samples=len(train), validation_samples=len(val))
        atomic_json(output / "progress.json", status)
        print(f"{name}: preflight OK; Train={len(train)}, Validation={len(val)}", flush=True)
        scores = {}
        checkpoint = output / "forest_checkpoint.json"
        if config["kind"] == "decision_tree":
            model = DecisionTreeRegressor(**{k: v for k, v in config.items() if k != "kind"}).fit(X, y)
            estimate = model.predict(Xval) * 1e6
            scores["decision_tree"] = regression_metrics(actual, estimate)
            selected, n_fitted = "decision_tree", None
        else:
            forest = RandomForestRegressor(**{k: v for k, v in config.items() if k != "kind"})
            rng = np.random.default_rng(config["seed"])
            if resume and checkpoint.is_file():
                saved = json.loads(checkpoint.read_text(encoding="utf-8"))
                if (saved["config"] != config or saved["dataset_fingerprint"] != dataset["fingerprint"]
                        or saved["split_id"] != split["split_id"] or saved["script_sha256"] != sha256_file(Path(__file__))
                        or saved["source_sha256"] != source_hash()):
                    raise ValueError("Checkpoint config, input or implementation differs")
                forest = model_from_payload(saved["model"])
                scores = saved["scores"]
                completed = len(forest.trees)
                if not 1 <= completed <= config["n_estimators"]:
                    raise ValueError("Invalid checkpoint tree count")
                for _ in range(completed):
                    rng.integers(0, len(X), size=len(X))
                    rng.integers(0, np.iinfo(np.int32).max)
                running = forest.predict(Xval) * completed
            else:
                completed, running = 0, np.zeros(len(val))
                forest.n_features = X.shape[1]
            for index in range(completed + 1, config["n_estimators"] + 1):
                indices = rng.integers(0, len(X), size=len(X))
                seed = int(rng.integers(0, np.iinfo(np.int32).max))
                params = {k: v for k, v in forest.params.items() if k not in ("n_estimators", "seed")}
                tree = DecisionTreeRegressor(**params, seed=seed).fit(X[indices], y[indices])
                forest.trees.append(tree)
                running += tree.predict(Xval)
                scores[str(index)] = regression_metrics(actual, running * (1e6 / index))
                status.update(completed_trees=index, elapsed_seconds=time.perf_counter() - started,
                              latest_mae_million=scores[str(index)]["mae_million_vnd"])
                atomic_json(output / "progress.json", status)
                print(f"{name}: trees={index}, MAE={scores[str(index)]['mae_million_vnd']:.3f} million", flush=True)
                if index % 3 == 0 or index == config["n_estimators"]:
                    forest.params["n_estimators"] = index
                    atomic_json(checkpoint, {"config": config, "dataset_fingerprint": dataset["fingerprint"],
                                             "split_id": split["split_id"], "script_sha256": sha256_file(Path(__file__)),
                                             "source_sha256": source_hash(), "scores": scores,
                                             "model": model_payload(forest)})
            n_fitted = len(forest.trees)
            best = min(range(1, n_fitted + 1), key=lambda i: (scores[str(i)]["mae_vnd"], i))
            forest.trees = forest.trees[:best]
            forest.params["n_estimators"] = best
            model = forest
            selected = str(best)
            estimate = model.predict(Xval) * 1e6
        score = regression_metrics(actual, estimate)
        if not np.isclose(score["mae_vnd"], scores[selected]["mae_vnd"], rtol=1e-12, atol=1e-5):
            raise ValueError("Selected model and saved Validation score disagree")
        atomic_json(output / "model.json", model_payload(model))
        write_json(output / "preprocessing.json", prep.to_dict())
        with (output / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", "prediction_vnd"])
            writer.writerows((row["observation_id"], float(actual_i), float(pred))
                             for row, actual_i, pred in zip(val, actual, estimate))
        summary = {"config_name": name, "config": config, "source_run": SOURCE,
                   "dataset_id": metadata["dataset_id"], "dataset_fingerprint": dataset["fingerprint"],
                   "split_id": split["split_id"], "usage_id": usage_id, "train_samples": len(train),
                   "validation_samples": len(val), "validation_scores": scores, "selected": selected,
                   "trees_fitted": n_fitted, "test_scored": False, "preprocessing_fit_partition": "train",
                   "caveat": "Validation was repeatedly used for tuning; performance is not independent.",
                   "source_sha256": source_hash(), "script_sha256": sha256_file(Path(__file__))}
        atomic_json(output / "summary.json", summary)
        status.update(status="complete", selected=selected, mae_million=score["mae_million_vnd"])
        atomic_json(output / "progress.json", status)
        print(f"{name}: complete; selected={selected}, MAE={score['mae_million_vnd']:.3f} million", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        atomic_json(output / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, choices=tuple(CONFIGS))
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    main(args.config, args.usage_id, args.resume)
