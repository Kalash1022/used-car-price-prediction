"""Regression metrics implemented in NumPy; monetary errors are on original VND."""

import numpy as np


def regression_metrics(actual, predicted):
    actual, predicted = np.asarray(actual, dtype=np.float64), np.asarray(predicted, dtype=np.float64)
    if actual.ndim != 1 or predicted.shape != actual.shape or not len(actual):
        raise ValueError("Metrics require matching nonempty one-dimensional arrays")
    if not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("Metrics require finite values")
    error = predicted - actual
    mae, mse = float(np.mean(np.abs(error))), float(np.mean(error ** 2))
    total = float(np.sum((actual - actual.mean()) ** 2))
    r2 = None if len(actual) < 2 or total == 0 else float(1 - np.sum(error ** 2) / total)
    return {"n_samples": len(actual), "mae_vnd": mae, "mae_million_vnd": mae / 1_000_000,
            "mse_vnd2": mse, "rmse_vnd": float(np.sqrt(mse)), "rmse_million_vnd": float(np.sqrt(mse)) / 1_000_000,
            "r2": r2, "r2_undefined_reason": "fewer_than_two_samples" if len(actual) < 2 else
                "constant_target" if total == 0 else None,
            "nonpositive_predictions": int(np.sum(predicted <= 0))}


def subgroup_metrics(rows, actual, predicted, field):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    if len(rows) != len(actual) or len(predicted) != len(rows):
        raise ValueError("Rows and predictions must have matching lengths")
    groups = {}
    for i, row in enumerate(rows):
        value = row.get(field)
        key = "unknown" if value is None or not str(value).strip() else str(value).strip()
        groups.setdefault(key, []).append(i)
    return {key: regression_metrics(actual[indices], predicted[indices]) for key, indices in sorted(groups.items())}
