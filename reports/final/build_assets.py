"""Build report figures from frozen datasets and saved Validation results.

This script never fits a model and never scores Test. Run from the repo root:
    .venv/Scripts/python.exe reports/final/build_assets.py
"""
import csv
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".mplcache"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from car_price_ml.splitting import partition_rows

OUT = Path(__file__).resolve().parent
REPORT_ONLY = os.environ.get("CAR_REPORT_FIGURES_ONLY") == "1"
FIG = OUT / ("figures_report_times" if REPORT_ONLY else "figures")
FIG.mkdir(exist_ok=True)
DATASET = "used-cars-v1-d35c47b5b4f3a7ac"
DATA = ROOT / "data/ml" / DATASET
SOURCES = {}


def read_json(relative):
    p = ROOT / relative
    SOURCES[relative] = hashlib.sha256(p.read_bytes()).hexdigest()
    return json.loads(p.read_text(encoding="utf-8"))


def read_csv(relative):
    p = ROOT / relative
    SOURCES[relative] = hashlib.sha256(p.read_bytes()).hexdigest()
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(name):
    if REPORT_ONLY and name.endswith("_slide"):
        plt.close()
        return
    plt.savefig(FIG / (name + ".pdf"), bbox_inches="tight", facecolor="white")
    plt.savefig(FIG / (name + ".png"), bbox_inches="tight", facecolor="white", dpi=170)
    plt.close()


def metrics(actual, predicted):
    error = predicted - actual
    return {
        "n": int(len(actual)), "mae": float(np.abs(error).mean() / 1e6),
        "rmse": float(np.sqrt(np.mean(error ** 2)) / 1e6),
        "r2": float(1 - np.sum(error ** 2) / np.sum((actual - actual.mean()) ** 2)),
        "median_ae": float(np.median(np.abs(error)) / 1e6),
        "p90_ae": float(np.quantile(np.abs(error), .9) / 1e6),
        "bias": float(error.mean() / 1e6),
        "within_20_pct": float(np.mean(np.abs(error) <= actual * .2) * 100),
    }


font_manager.fontManager.addfont("C:/Windows/Fonts/times.ttf" if REPORT_ONLY else "C:/Windows/Fonts/arial.ttf")
plt.rcParams.update({"font.family": "Times New Roman" if REPORT_ONLY else "Arial", "font.size": 11 if REPORT_ONLY else 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.labelcolor": "#31445A", "text.color": "#17324D",
                     "xtick.color": "#526273", "ytick.color": "#526273",
                     "axes.titleweight": "bold", "pdf.fonttype": 42})
NAVY, TEAL, ORANGE = "#17324D", "#008995", "#DD8B39"

rows = read_csv(f"data/ml/{DATASET}/observations.csv")
quality = read_json(f"data/ml/{DATASET}/quality.json")
manifest = read_json(f"data/ml/{DATASET}/manifest.json")
forest_reference = read_json("reports/forest_depth100_20261213/summary.json")
run = forest_reference["source_run"]
split = read_json(f"experiments/{run}/splits.json")
parts = partition_rows(rows, split)
assert {k: len(v) for k, v in parts.items()} == {"train": 32564, "validation": 4496, "test": 2371}
val = parts["validation"]
train = parts["train"]
actual = np.array([float(x["price"]) for x in val])

# The exact sweep stores predictions only for trees changed by the depth limit.
# Missing depth-60 files refer to trees reused exactly from the depth-100 source.
prediction = []
for index in range(1, 52):
    p = ROOT / f"reports/forest_exact_depths_50_99_20261213/predictions/depth_060/tree_{index:03}.npy"
    if p.exists():
        meta = read_json(p.with_suffix(".json").relative_to(ROOT).as_posix())
        assert hashlib.sha256(p.read_bytes()).hexdigest() == meta["prediction_sha256"]
    else:
        p = ROOT / f"reports/forest_depth100_20261213/trees/prediction_{index:03}.npy"
    SOURCES[p.relative_to(ROOT).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    prediction.append(np.load(p, allow_pickle=False))
forest_pred = np.mean(prediction, axis=0) * 1e6
forest_result = read_json("reports/forest_exact_depths_50_99_20261213/results/depth_060.json")["validation_scores"]["51"]
forest_metrics = metrics(actual, forest_pred)
assert abs(forest_metrics["mae"] - forest_result["mae_million_vnd"]) < 1e-7
assert abs(forest_metrics["rmse"] - forest_result["rmse_million_vnd"]) < 1e-7

weighted = read_json("reports/knn_weighted_20261213/summary.json")
knn_rows = read_csv("reports/knn_weighted_20261213/validation_predictions.csv")
lookup = {r["observation_id"]: r for r in knn_rows}
assert len(lookup) == len(val)
knn_pred = np.array([float(lookup[r["observation_id"]]["power1_k5"]) for r in val])
assert np.array_equal(actual, np.array([float(lookup[r["observation_id"]]["actual_vnd"]) for r in val]))
knn_metrics = metrics(actual, knn_pred)
assert abs(knn_metrics["mae"] - weighted["scores"]["power1_k5"]["mae_million_vnd"]) < 1e-7
tree = read_json("reports/tree_gain100_depth_1_100_20261213/summary.json")
linear = read_json("reports/log_linear_converged_20261213/summary.json")
raw_linear = read_json("reports/linear_convergence_20261213/summary.json")
uniform = read_json("reports/knn_step1_comparison_20261213/summary.json")
baseline = read_json("reports/knn_assessment_20261212/summary.json")["same_validation_reference"]["grouped_median"]

evidence = {
    "dataset_id": DATASET, "split_id": split["split_id"],
    "partition_counts": {k: len(v) for k, v in parts.items()},
    "forest_recovered_validation_metrics": forest_metrics,
    "weighted_knn_recovered_validation_metrics": knn_metrics,
    "test_scored": False, "models_fitted": False,
    "full_dataset_numeric_summary": quality["numeric_summary"],
    "validation_price_bands": {}, "validation_mileage_groups": {},
}
for name, mask in [
    ("under_500m", actual < 500e6),
    ("500m_to_1b", (actual >= 500e6) & (actual < 1e9)),
    ("1b_or_above", actual >= 1e9),
]:
    evidence["validation_price_bands"][name] = {"forest": metrics(actual[mask], forest_pred[mask]), "knn": metrics(actual[mask], knn_pred[mask])}
missing = np.array([not r["mileage"] for r in val])
for name, mask in [("missing", missing), ("observed", ~missing)]:
    evidence["validation_mileage_groups"][name] = {"forest": metrics(actual[mask], forest_pred[mask]), "knn": metrics(actual[mask], knn_pred[mask])}

# EDA uses all accepted observations; it is descriptive, never a fitting input.
fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.15))
sources = Counter(r["source"] for r in rows)
labels, values = zip(*sources.most_common())
axes[0].barh([{"bonbanh": "Bonbanh", "chotot": "Chợ Tốt", "oto": "Oto"}[x] for x in labels][::-1], values[::-1], color=TEAL)
for i, value in enumerate(values[::-1]): axes[0].text(value + 220, i, f"{value:,}", va="center", fontsize=10)
axes[0].set_xlim(0, max(values) * 1.25)
axes[0].set_xlabel("Số quan sát được giữ")
axes[0].set_title("Ba nguồn dữ liệu")
prices = np.array([float(r["price"]) / 1e6 for r in rows])
axes[1].hist(prices, bins=np.geomspace(prices.min(), prices.max(), 45), color=NAVY, alpha=.9)
axes[1].set_xscale("log")
axes[1].set_xlabel("Giá rao bán (triệu VND, trục log)")
axes[1].set_ylabel("Số quan sát")
axes[1].set_title("Phân bố giá rao bán")
axes[1].axvline(np.median(prices), color=ORANGE, linestyle="--", label="Trung vị 489 triệu")
axes[1].legend(frameon=False, fontsize=9)
fig.tight_layout(w_pad=3)
save("data_sources_prices")

fields = [("engine_capacity_l", "Dung tích"), ("seller_type", "Người bán"), ("trim", "Phiên bản"), ("origin", "Xuất xứ"), ("mileage", "Kilomet"), ("body_type", "Kiểu thân xe")]
fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.2))
missing_pct = [100 * sum(not r[key] for r in rows) / len(rows) for key, _ in fields]
axes[0].barh([x[1] for x in fields][::-1], missing_pct[::-1], color=ORANGE)
for i, value in enumerate(missing_pct[::-1]): axes[0].text(value + .8, i, f"{value:.1f}%", va="center")
axes[0].set_xlim(0, 65)
axes[0].set_xlabel("Tỷ lệ ô để trống (%)")
axes[0].set_title("Giá trị để trống sau xử lý")
brands = Counter(r["brand"] for r in rows).most_common(8)
axes[1].barh([x[0] for x in brands][::-1], [x[1] for x in brands][::-1], color=TEAL)
axes[1].set_xlabel("Số quan sát")
axes[1].set_title("Tám nhãn hãng có nhiều mẫu nhất")
fig.tight_layout(w_pad=3)
save("data_missing_brands")

model_labels = ["Trung vị nhóm", "Linear log", "Ridge log", "KNN trọng số", "Decision Tree", "Random Forest"]
model_mae = [baseline["mae_million_vnd"], linear["results"]["log_ridge_0"]["validation"]["mae_million_vnd"], linear["results"]["log_ridge_1e-05"]["validation"]["mae_million_vnd"], knn_metrics["mae"], tree["validation_scores"]["55"]["mae_million_vnd"], forest_metrics["mae"]]
fig, ax = plt.subplots(figsize=(9.5, 3.8))
bars = ax.barh(model_labels[::-1], model_mae[::-1], color=[TEAL, NAVY, "#778B9D", "#778B9D", "#A9B6C2", "#D3DAE0"])
for bar, v in zip(bars, model_mae[::-1]): ax.text(v + 3, bar.get_y() + bar.get_height()/2, f"{v:.2f}", va="center", fontweight="bold")
ax.set_xlim(0, 305)
ax.set_xlabel("MAE Validation (triệu VND) — càng thấp càng tốt")
ax.grid(axis="x", alpha=.15); ax.set_axisbelow(True)
fig.tight_layout()
save("model_mae")

fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.4))
for depth, color in [(60, TEAL), (62, ORANGE), (59, "#8093A5")]:
    d = read_json(f"reports/forest_exact_depths_50_99_20261213/results/depth_{depth:03}.json")
    xs = sorted(int(k) for k in d["validation_scores"])
    ys = [d["validation_scores"][str(k)]["mae_million_vnd"] for k in xs]
    axes[0].plot(xs, ys, label=f"Độ sâu {depth}", color=color, linewidth=1.6)
axes[0].scatter([51], [forest_metrics["mae"]], color=TEAL, s=42, zorder=4)
axes[0].set_xlabel("Số cây"); axes[0].set_ylabel("MAE Validation (triệu VND)")
axes[0].set_title("Số cây không cải thiện đơn điệu")
axes[0].legend(frameon=False, fontsize=9)
depths = list(range(56, 66))
best_scores = []
best_counts = []
for depth in depths:
    d = read_json(f"reports/forest_exact_depths_50_99_20261213/results/depth_{depth:03}.json")
    best_counts.append(d["best_trees"])
    best_scores.append(d["validation_scores"][str(d["best_trees"])]["mae_million_vnd"])
axes[1].plot(depths, best_scores, marker="o", color=TEAL)
axes[1].set_xticks(depths)
axes[1].set_xlabel("Độ sâu tối đa của mỗi cây")
axes[1].set_ylabel("MAE thấp nhất trong 1–100 cây")
axes[1].set_title("Vùng độ sâu 56–65 đã hoàn tất")
fig.tight_layout(w_pad=2)
save("forest_sweep")

fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.4))
xs = list(range(1, 21))
axes[0].plot(xs, [uniform["results"][str(k)]["overall"]["mae_million_vnd"] for k in xs], marker=".", label="Trung bình đều", color=ORANGE)
axes[0].plot(xs, [weighted["scores"][f"power1_k{k}"]["mae_million_vnd"] for k in xs], marker=".", label="Trọng số 1/d", color=TEAL)
axes[0].plot(xs, [weighted["scores"][f"power2_k{k}"]["mae_million_vnd"] for k in xs], linestyle=":", label="Trọng số 1/d²", color=NAVY)
axes[0].set_xlabel("k — số xe lân cận"); axes[0].set_ylabel("MAE Validation (triệu VND)")
axes[0].set_xticks([1, 2, 5, 10, 15, 20]); axes[0].legend(frameon=False, fontsize=9)
axes[0].set_title("KNN: lựa chọn k phụ thuộc trọng số")
for name, color in [("log_ridge_0", TEAL), ("log_ridge_1e-05", ORANGE)]:
    points = linear["results"][name]["gradient_checkpoints"]
    axes[1].plot([max(1, p["extra_equivalent_updates"]) for p in points], [p["gradient_norm"] for p in points], color=color, label="Không Ridge" if name=="log_ridge_0" else r"Ridge $10^{-5}$")
axes[1].set_xscale("log"); axes[1].set_yscale("log")
axes[1].axhline(1e-6, color=NAVY, linestyle="--", linewidth=1)
axes[1].set_xlabel("Số cập nhật GD tương đương (trục log)")
axes[1].set_ylabel("Chuẩn gradient (trục log)")
axes[1].set_title("Hội tụ số học của Linear log")
axes[1].legend(frameon=False, fontsize=9)
fig.tight_layout(w_pad=2)
save("knn_linear_tuning")

fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.4))
x = np.arange(3)
bands = list(evidence["validation_price_bands"].values())
axes[0].bar(x-.18, [v["forest"]["mae"] for v in bands], .36, label="Random Forest", color=TEAL)
axes[0].bar(x+.18, [v["knn"]["mae"] for v in bands], .36, label="KNN trọng số", color=NAVY)
axes[0].set_xticks(x, ["<500 triệu", "500 triệu–<1 tỷ", "≥1 tỷ"])
axes[0].set_ylabel("MAE Validation (triệu VND)")
axes[0].set_title("Sai số lớn hơn ở nhóm xe đắt")
axes[0].legend(frameon=False, fontsize=9)
axes[1].scatter(actual/1e6, forest_pred/1e6, s=8, alpha=.35, color=TEAL, edgecolors="none", rasterized=True)
lim = max(actual.max(), forest_pred.max()) / 1e6
axes[1].plot([10, lim], [10, lim], color=ORANGE, linestyle="--", linewidth=1)
axes[1].set_xscale("log"); axes[1].set_yscale("log")
axes[1].set_xlabel("Giá rao quan sát (triệu VND, log)")
axes[1].set_ylabel("Giá Forest dự đoán (triệu VND, log)")
axes[1].set_title("4.496 dự đoán Validation đã lưu")
fig.tight_layout(w_pad=2)
save("error_analysis")

# Separate large-label charts for projection; report figures keep denser axes.
plt.rcParams.update({"font.size": 16, "axes.labelsize": 15,
                     "xtick.labelsize": 14, "ytick.labelsize": 15})
fig, ax = plt.subplots(figsize=(5.5, 3.4))
ax.barh(["Oto", "Chợ Tốt", "Bonbanh"], [4995, 16318, 18118], color=TEAL)
for i, value in enumerate([4995, 16318, 18118]): ax.text(value+300, i, f"{value:,}", va="center", fontsize=16)
ax.set_xlim(0, 23000); ax.set_xlabel("Số tin được giữ")
ax.set_xticks([0, 10000, 20000], ["0", "10.000", "20.000"])
fig.tight_layout(); save("sources_slide")

fig, ax = plt.subplots(figsize=(8.7, 3.5))
bars = ax.barh(model_labels[::-1], model_mae[::-1], color=[TEAL, NAVY, "#778B9D", "#778B9D", "#A9B6C2", "#D3DAE0"])
for bar, value in zip(bars, model_mae[::-1]): ax.text(value+3, bar.get_y()+bar.get_height()/2, f"{value:.2f}", va="center", fontsize=15)
ax.set_xlim(0, 305); ax.set_xlabel("MAE Validation (triệu VND)")
ax.set_xticks([0, 100, 200, 300]); fig.tight_layout(); save("mae_slide")

fig, ax = plt.subplots(figsize=(8.3, 3.0))
ax.plot(depths, best_scores, color=TEAL, marker="o", linewidth=2)
ax.scatter([60], [forest_metrics["mae"]], s=100, color=ORANGE, zorder=5)
ax.annotate("60 / 51 cây", (60,forest_metrics["mae"]), (60.7,93.45), color=NAVY, fontsize=15)
ax.set_xlabel("Độ sâu tối đa mỗi cây"); ax.set_ylabel("MAE tốt nhất\n(triệu VND)")
ax.set_xticks(depths); fig.tight_layout(); save("forest_slide")

fig, ax = plt.subplots(figsize=(8.3, 3.0))
ax.plot(xs, [uniform["results"][str(k)]["overall"]["mae_million_vnd"] for k in xs], color=ORANGE, marker=".", label="Trung bình đều")
ax.plot(xs, [weighted["scores"][f"power1_k{k}"]["mae_million_vnd"] for k in xs], color=TEAL, marker=".", label="Trọng số 1/d")
ax.set_xlabel("k — số xe lân cận"); ax.set_ylabel("MAE Validation\n(triệu VND)")
ax.set_xticks([1,2,5,10,15,20]); ax.legend(frameon=False, fontsize=13)
fig.tight_layout(); save("knn_slide")

fig, ax = plt.subplots(figsize=(8.3, 3.0))
ax.bar(x-.18, [v["forest"]["mae"] for v in bands], .36, label="Random Forest", color=TEAL)
ax.bar(x+.18, [v["knn"]["mae"] for v in bands], .36, label="KNN trọng số", color=NAVY)
ax.set_xticks(x, ["<500 triệu", "500 triệu–<1 tỷ", "≥1 tỷ"])
ax.set_ylabel("MAE Validation\n(triệu VND)")
ax.legend(frameon=False, fontsize=13); fig.tight_layout(); save("error_slide")

evidence["source_sha256"] = SOURCES
(OUT / "report_evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
def vn(value):
    return f"{value:,.3f}".replace(",", "X").replace(".", ",").replace("X", ".")

macros = {
    "BandMiddleForest": evidence["validation_price_bands"]["500m_to_1b"]["forest"]["mae"],
    "BandMiddleKNN": evidence["validation_price_bands"]["500m_to_1b"]["knn"]["mae"],
    "BandHighForest": evidence["validation_price_bands"]["1b_or_above"]["forest"]["mae"],
    "BandHighKNN": evidence["validation_price_bands"]["1b_or_above"]["knn"]["mae"],
    "MissingForest": evidence["validation_mileage_groups"]["missing"]["forest"]["mae"],
    "ObservedForest": evidence["validation_mileage_groups"]["observed"]["forest"]["mae"],
}
(OUT / "metrics_macros.tex").write_text("\n".join("\\newcommand{\\" + k + "}{" + vn(v) + "}" for k, v in macros.items()) + "\n", encoding="utf-8")
print(json.dumps({k:v for k,v in evidence.items() if k != "source_sha256"}, ensure_ascii=True, indent=2))
