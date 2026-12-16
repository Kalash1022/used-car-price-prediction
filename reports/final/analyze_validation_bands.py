"""Reconstruct model predictions on the existing Validation set and summarize price bands."""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from car_price_ml.models.baseline.model import MedianBaseline
from car_price_ml.models.linear.model import LinearRegression
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.splitting import partition_rows

def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

def read_csv(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

rows = read_csv("data/ml/used-cars-v1-d35c47b5b4f3a7ac/observations.csv")
source_run = read_json("reports/forest_depth100_20261213/summary.json")["source_run"]
parts = partition_rows(rows, read_json(f"experiments/{source_run}/splits.json"))
train, validation = parts["train"], parts["validation"]
actual = np.array([float(row["price"]) for row in validation])
train_y = np.array([float(row["price"]) for row in train])
ids = [row["observation_id"] for row in validation]

def aligned_csv(path, col):
    records = read_csv(path)
    by_id = {row["observation_id"]: row for row in records}
    if len(by_id) != len(records) or set(ids) != set(by_id):
        raise ValueError(f"Validation IDs differ in {path}")
    result = []
    for ident, price in zip(ids, actual):
        row = by_id[ident]
        if float(row["actual_vnd"]) != price:
            raise ValueError(f"Validation price differs for {ident}")
        result.append(float(row[col]))
    return np.array(result)

predictions = {}
for name, grouped in [("Baseline toàn cục", False), ("Baseline nhóm", True)]:
    predictions[name] = MedianBaseline(grouped=grouped, min_group_size=20).fit(train, train_y).predict(validation)

pre = Preprocessor.from_dict(read_json("reports/linear_convergence_20261213/preprocessing.json"))
X = pre.transform(validation)
for label, model in [("Linear giá gốc", "linear_regression"), ("Ridge giá gốc", "ridge_regression")]:
    state = read_json(f"reports/linear_convergence_20261213/{model}.json")["state"]
    predictions[label] = LinearRegression.from_dict(state).predict(X) * 1e6

log_csv = "reports/log_linear_converged_20261213/validation_predictions.csv"
predictions["Linear log"] = aligned_csv(log_csv, "log_ridge_0")
predictions["Ridge log"] = aligned_csv(log_csv, "log_ridge_1e-05")
predictions["Decision Tree"] = aligned_csv("reports/tree_gain100_depth_1_100_20261213/validation_predictions.csv", "depth_55")
predictions["KNN trọng số"] = aligned_csv("reports/knn_weighted_20261213/validation_predictions.csv", "power1_k5")

trees = []
for i in range(1, 52):
    p = ROOT / f"reports/forest_exact_depths_50_99_20261213/predictions/depth_060/tree_{i:03}.npy"
    if p.exists():
        meta = json.loads(p.with_suffix(".json").read_text(encoding="utf-8"))
        if hashlib.sha256(p.read_bytes()).hexdigest() != meta["prediction_sha256"]:
            raise ValueError(f"Prediction file differs from manifest: {p}")
    else:
        p = ROOT / f"reports/forest_depth100_20261213/trees/prediction_{i:03}.npy"
    trees.append(np.load(p, allow_pickle=False))
predictions["Random Forest"] = np.mean(trees, axis=0) * 1e6

masks = [actual < 500e6, (actual >= 500e6) & (actual < 1e9), actual >= 1e9]
result = {
    "dataset": "used-cars-v1-d35c47b5b4f3a7ac",
    "split_run": source_run,
    "partition": "validation",
    "observations": len(actual),
    "band_counts": [int(mask.sum()) for mask in masks],
    "unit": "million VND",
    "methods": {
        "baselines": "Recomputed train medians using the saved baseline rules; compared with recorded overall MAE.",
        "linear_raw": "Predictions reconstructed from saved model and preprocessing.",
        "other_models": "Predictions loaded from saved validation CSVs or per-tree prediction arrays.",
    },
    "models": {},
}
for name, pred in predictions.items():
    if pred.shape != actual.shape or not np.isfinite(pred).all():
        raise ValueError(f"Invalid prediction shape or values: {name}")
    error = np.abs(pred - actual) / 1e6
    result["models"][name] = {
        "mae": float(error.mean()),
        "mae_by_band": [float(error[mask].mean()) for mask in masks],
    }

def vn(value):
    return f"{value:,.3f}".replace(",", "X").replace(".", ",").replace("X", ".")

lines = [r"\begin{tabularx}{\linewidth}{@{}Y r r r r@{}}",
         r"\toprule\textbf{Mô hình}&\textbf{< 500 tr.}&\textbf{500 tr.--< 1 tỷ}&\textbf{$\geq$ 1 tỷ}&\textbf{Tổng}\\\midrule"]
for name, vals in result["models"].items():
    nums = vals["mae_by_band"] + [vals["mae"]]
    lines.append(name + "&" + "&".join(vn(value) for value in nums) + r"\\")
lines.extend([r"\bottomrule", r"\end{tabularx}"])
(OUT / "validation_error_by_price.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(OUT / "validation_error_by_price.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=True, indent=2))
