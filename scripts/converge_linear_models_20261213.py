"""Continue two saved batch-GD models using quadratic spectral acceleration.

For this quadratic objective, applying repeated GD updates can be represented
in an eigenspace without physically executing every update. Each checkpoint is
accepted only after computing the original full-data gradient directly.
"""

import argparse
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import tempfile
import time
import uuid

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.linear import loss_and_gradient
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage


SOURCE_RUN = "20261212T173105_83d4d31d"
OUTPUT = Path("reports/linear_convergence_20261213")
NAMES = ("linear_regression", "ridge_regression")


def grad_norm(X, y, theta, ridge):
    loss, weights_grad, bias_grad = loss_and_gradient(X, y, theta[:-1], theta[-1], ridge)
    return loss, float(math.sqrt(float(weights_grad @ weights_grad) + bias_grad ** 2))


def solve_continuation(X, y, original, name):
    """Find a checkpoint with original full-batch gradient norm <= tolerance."""
    n, p = X.shape
    offset = float(y.mean())
    centered = y - offset
    gram = np.empty((p + 1, p + 1), dtype=np.float64)
    gram[:-1, :-1] = (X.T @ X) / n
    gram[-1, :-1] = gram[:-1, -1] = X.mean(axis=0)
    gram[-1, -1] = 1.0
    ridge, rate = original.params["ridge"], original.params["learning_rate"]
    gram[np.arange(p), np.arange(p)] += ridge
    rhs = np.r_[(X.T @ centered) / n, centered.mean()]
    eigenvalues, basis = np.linalg.eigh(gram)
    max_eigen = float(eigenvalues[-1])
    if eigenvalues[0] < -max(1e-10, max_eigen * 1e-12):
        raise ValueError("Quadratic matrix is not positive semidefinite")
    if not 0 < rate * max_eigen < 1:
        raise ValueError("Existing learning rate is unstable for the quadratic objective")
    theta0 = np.r_[original.weights, original.intercept - offset]
    residual = rhs - gram @ theta0
    projected = basis.T @ residual
    # Numerical zero eigenvalues correspond to exact redundant feature columns.
    active = eigenvalues > max(1e-14, max_eigen * 1e-13)
    log_factors = np.log1p(-2.0 * rate * eigenvalues[active])
    if not np.isfinite(log_factors).all():
        raise ValueError("Spectral GD acceleration requires nonnegative update factors")
    actual_theta0 = theta0.copy()
    actual_theta0[-1] += offset
    loss0, norm0 = grad_norm(X, y, actual_theta0, ridge)
    history = [{"extra_equivalent_updates": 0, "gradient_norm": norm0, "loss": loss0}]

    def checkpoint(updates):
        multiplier = np.zeros_like(eigenvalues)
        multiplier[active] = -np.expm1(updates * log_factors) / eigenvalues[active]
        candidate = theta0 + basis @ (multiplier * projected)
        candidate[-1] += offset
        loss, norm = grad_norm(X, y, candidate, ridge)
        if not np.isfinite(candidate).all() or not math.isfinite(loss) or not math.isfinite(norm):
            raise ValueError("Nonfinite continuation checkpoint")
        return candidate, loss, norm

    tolerance = original.params["tolerance"]
    print(f"{name}: start gradient norm={norm0:.9g}, tolerance={tolerance}", flush=True)
    if norm0 <= tolerance:
        return actual_theta0, history, 0, eigenvalues, active
    for power in range(53):
        steps = 1 << power
        candidate, loss, norm = checkpoint(steps)
        history.append({"extra_equivalent_updates": steps, "gradient_norm": norm, "loss": loss})
        if power % 8 == 0 or norm <= tolerance:
            print(f"{name}: equivalent extra updates={steps}, full gradient norm={norm:.9g}", flush=True)
            atomic_json(OUTPUT / "progress.json", {"status": "running", "model": name, "history": history})
        if norm <= tolerance:
            return candidate, history, steps, eigenvalues, active
    raise ValueError(f"{name}: did not reach tolerance at numerically stable checkpoints; final gradient norm={norm}")


def main(usage_id):
    start = time.perf_counter()
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    metadata, bundle, split = load_run(SOURCE_RUN)
    folder = Path("data/ml") / metadata["dataset_id"]
    manifest = verify_dataset(folder)
    if manifest["fingerprint"] != metadata["dataset_fingerprint"]:
        raise ValueError("Source dataset fingerprint mismatch")
    parts = partition_rows(read_rows(folder / "observations.csv"), split)
    train, val = parts["train"], parts["validation"]
    assert_not_reserved(train + val)
    protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
    if protected & {row["group_id"] for row in train + val}:
        raise ValueError("Train/Validation contains protected groups")
    if not {row["group_id"] for row in parts["test"]}.issubset(protected):
        raise ValueError("Source Test groups are not protected")
    state = bundle["preprocessing"]
    prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
    if prep.to_dict() != state:
        raise ValueError("Train preprocessing differs from source run")
    X, Xval = prep.transform(train), prep.transform(val)
    y, yval = targets(train) / 1_000_000, targets(val)
    OUTPUT.mkdir(parents=True)
    write_json(OUTPUT / "preprocessing.json", prep.to_dict())
    completed, estimates, serialized = {}, {}, {}
    for name in NAMES:
        print(f"Continuing {name} with the original objective and tolerance.", flush=True)
        model = model_from_payload(bundle["models"][name])
        theta, history, equivalent, eigenvalues, active = solve_continuation(X, y, model, name)
        model.weights = theta[:-1]
        model.intercept = float(theta[-1])
        model.n_iterations += equivalent
        model.params["max_iterations"] = max(model.params["max_iterations"], model.n_iterations)
        model.converged = True
        # After the original dense history, continuation contains checkpoint losses only.
        model.loss_history.extend(item["loss"] for item in history[1:])
        serialized[name] = model_payload(model)
        serialized[name]["state"]["continuation_method"] = "quadratic_spectral_acceleration"
        serialized[name]["state"]["loss_history_continuation_is_sampled"] = True
        write_json(OUTPUT / (name + ".json"), serialized[name])
        estimate = model.predict(Xval) * 1_000_000
        estimates[name] = estimate
        completed[name] = {"converged": True, "actual_gradient_norm": history[-1]["gradient_norm"],
                           "tolerance": model.params["tolerance"],
                           "prior_executed_updates": bundle["models"][name]["state"]["n_iterations"],
                           "extra_equivalent_gd_updates": equivalent,
                           "total_equivalent_gd_updates": model.n_iterations,
                           "continuation_method": "quadratic_spectral_acceleration",
                           "spectral_active_dimensions": int(np.sum(active)),
                           "gradient_checkpoints": history,
                           "validation": regression_metrics(yval, estimate),
                           "train": regression_metrics(y * 1_000_000, model.predict(X) * 1_000_000),
                           "model_sha256": sha256_file(OUTPUT / (name + ".json") )}
        atomic_json(OUTPUT / "progress.json", {"status": "running", "completed": completed})
        print(f"{name}: converged, validation MAE={completed[name]['validation']['mae_million_vnd']:.3f} million", flush=True)
    selected = min(NAMES, key=lambda name: (completed[name]["validation"]["mae_vnd"], name))
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    new_bundle = {**bundle, "run_id": run_id, "selected_model": selected, "models": serialized}
    with tempfile.TemporaryDirectory(prefix=".linear-converged-", dir="experiments") as temporary:
        staging = Path(temporary)
        model_staging = staging / "model"
        model_staging.mkdir()
        write_json(model_staging / "bundle.json", new_bundle)
        write_json(staging / "splits.json", split)
        with (staging / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "group_id", "actual_price_vnd", *NAMES])
            writer.writerows([row["observation_id"], row["group_id"], float(actual),
                              *[float(estimates[name][i]) for name in NAMES]]
                             for i, (row, actual) in enumerate(zip(val, yval)))
        scores = {name: {"overall": result["validation"]} for name, result in completed.items()}
        write_json(staging / "metrics.json", {"validation": scores})
        record = {"schema_version": 1, "run_id": run_id, "dataset_id": metadata["dataset_id"],
                  "dataset_fingerprint": manifest["fingerprint"], "split_id": split["split_id"],
                  "created_at": datetime.now(timezone.utc).isoformat(), "source_run_id": SOURCE_RUN,
                  "usage_id_before_training": usage_id, "partition_sizes": {name: len(rows) for name, rows in parts.items()},
                  "selected_model": selected, "selection_metric": "validation_mae_vnd",
                  "validation_scores": scores, "config": {name: serialized[name]["state"]["params"] for name in NAMES},
                  "preprocessing_fit_partition": "train", "feature_count": X.shape[1], "small_dataset_run": False,
                  "linear_converged": True, "ridge_converged": True,
                  "linear_iterations": completed["linear_regression"]["total_equivalent_gd_updates"],
                  "ridge_iterations": completed["ridge_regression"]["total_equivalent_gd_updates"],
                  "continuation_method": "quadratic_spectral_acceleration; iterations are equivalent, not individually executed",
                  "test_evaluated": False, "model_sha256": sha256_file(model_staging / "bundle.json"),
                  "split_sha256": sha256_file(staging / "splits.json"), "source_sha256": source_hash(),
                  "script_sha256": sha256_file(Path(__file__)), "seconds": time.perf_counter() - start}
        write_json(staging / "manifest.json", record)
        (staging / "report.md").write_text("# Linear convergence\n\n"
            "Continued with quadratic spectral acceleration; each final full-data gradient norm is below the original tolerance. "
            "Equivalent GD updates were not individually executed. Test was not scored.\n", encoding="utf-8")
        model_staging.rename(Path("saved_models") / run_id)
        staging.rename(Path("experiments") / run_id)
    summary = {"run_id": run_id, "source_run": SOURCE_RUN, "dataset_id": metadata["dataset_id"],
               "split_id": split["split_id"], "usage_id": usage_id, "train_samples": len(train),
               "validation_samples": len(val), "selected_model": selected, "results": completed,
               "test_evaluated": False, "caveat": "Repeated Validation use; no independent Test scored."}
    write_json(OUTPUT / "summary.json", summary)
    atomic_json(OUTPUT / "progress.json", {"status": "complete", "run_id": run_id, "completed": completed})
    print(json.dumps({"run_id": run_id, "selected_model": selected,
                      "results": {name: {key: value[key] for key in ("actual_gradient_norm", "tolerance",
                                  "extra_equivalent_gd_updates", "validation")} for name, value in completed.items()},
                      "test_evaluated": False}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
