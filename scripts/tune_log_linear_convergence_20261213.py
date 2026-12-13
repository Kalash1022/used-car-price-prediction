"""Compare converged linear/Ridge models on log prices using spectral GD checkpoints."""

import argparse
import csv
from pathlib import Path
import time
import traceback

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.linear import LinearRegression
from car_price_ml.models.serialization import model_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts import converge_linear_models_20261213 as continuation

SOURCE_RUN = "20261211T154918_44c9e632"
OUTPUT = Path("reports/log_linear_converged_20261213")
RIDGES = (0.0, 0.00001, 0.0001, 0.001, 0.01)


def main(usage_id):
    OUTPUT.mkdir(parents=True, exist_ok=False)
    progress = {"status": "preflight", "completed": []}
    write_json(OUTPUT / "run_status.json", progress)
    try:
        metadata, bundle, split = load_run(SOURCE_RUN)
        folder = Path("data/ml") / metadata["dataset_id"]
        dataset = verify_dataset(folder)
        if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
            raise ValueError("Dataset fingerprint mismatch")
        parts = partition_rows(read_rows(folder / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
        if protected & {row["group_id"] for row in train + val}:
            raise ValueError("Development rows overlap protected groups")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Some source Test groups are not protected")
        state = bundle["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from Train-only source")
        X, Xval = prep.transform(train), prep.transform(val)
        target = np.log(targets(train) / 1e6)
        actual = targets(val)
        continuation.OUTPUT = OUTPUT
        results, estimates = {}, {}
        progress.update(status="fitting", train_samples=len(train), validation_samples=len(val))
        write_json(OUTPUT / "run_status.json", progress)
        print(f"Preflight OK: Train={len(train)}, Validation={len(val)}", flush=True)
        for ridge in RIDGES:
            name = f"log_ridge_{ridge:g}"
            started = time.perf_counter()
            model = LinearRegression(learning_rate=0.03, ridge=ridge, tolerance=1e-6)
            model.weights = np.zeros(X.shape[1])
            model.intercept = float(target.mean())
            theta, history, equivalent, eigenvalues, active = continuation.solve_continuation(X, target, model, name)
            model.weights, model.intercept = theta[:-1], float(theta[-1])
            model.loss_history = [entry["loss"] for entry in history]
            model.converged = history[-1]["gradient_norm"] <= model.params["tolerance"]
            model.n_iterations = equivalent
            model.params["max_iterations"] = max(model.params["max_iterations"], equivalent)
            with np.errstate(over="raise", invalid="raise"):
                estimate = np.exp(model.predict(Xval)) * 1e6
            if not np.isfinite(estimate).all():
                raise ValueError("Nonfinite transformed predictions")
            estimates[name] = estimate
            state = model_payload(model)
            state["state"]["continuation_method"] = "quadratic_spectral_acceleration_from_initial_state"
            state["state"]["loss_history_continuation_is_sampled"] = True
            write_json(OUTPUT / (name + ".json"), {"target_transform": "log_million_vnd", "model": state})
            results[name] = {"ridge": ridge, "converged": model.converged,
                             "gradient_norm": history[-1]["gradient_norm"], "tolerance": model.params["tolerance"],
                             "equivalent_updates": equivalent, "executed_gd_updates": 0,
                             "spectral_active_dimensions": int(np.sum(active)),
                             "validation": regression_metrics(actual, estimate), "gradient_checkpoints": history,
                             "elapsed_seconds": time.perf_counter() - started}
            progress["completed"].append(name)
            write_json(OUTPUT / "run_status.json", progress)
            print(f"{name}: MAE={results[name]['validation']['mae_million_vnd']:.3f} million VND", flush=True)
        with (OUTPUT / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", *estimates])
            for index, row in enumerate(val):
                writer.writerow([row["observation_id"], float(actual[index]),
                                 *(float(pred[index]) for pred in estimates.values())])
        best = min(results, key=lambda key: (results[key]["validation"]["mae_vnd"], key))
        summary = {"source_run": SOURCE_RUN, "dataset_id": metadata["dataset_id"],
                   "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"],
                   "usage_id": usage_id, "train_samples": len(train), "validation_samples": len(val),
                   "target_transform": "log(price_vnd / 1e6)", "learning_rate": 0.03,
                   "method": "spectral equivalent of batch GD, not individual updates; direct full-gradient check",
                   "best_by_validation_mae": best, "results": results, "test_scored": False,
                   "caveat": "Validation reused repeatedly; experimental log model is not integrated into predict CLI.",
                   "script_sha256": sha256_file(Path(__file__)), "source_sha256": source_hash()}
        write_json(OUTPUT / "preprocessing.json", prep.to_dict())
        write_json(OUTPUT / "summary.json", summary)
        progress.update(status="complete", best=best)
        write_json(OUTPUT / "run_status.json", progress)
        print(f"Complete; best={best}", flush=True)
    except Exception as exc:
        progress.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        write_json(OUTPUT / "run_status.json", progress)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
