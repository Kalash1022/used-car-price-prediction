"""Build slide-only visuals from the project's saved Validation analysis."""
import json
import os
from pathlib import Path

OUT = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(OUT / ".mplcache"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LogNorm
import numpy as np

data = json.loads((OUT / "validation_error_by_price.json").read_text(encoding="utf-8"))
models = data["models"]
figures = OUT / "figures"
figures.mkdir(exist_ok=True)
font_manager.fontManager.addfont("C:/Windows/Fonts/arial.ttf")
plt.rcParams.update({
    "font.family": "Arial", "font.size": 15, "text.color": "#252525",
    "axes.labelcolor": "#252525", "xtick.color": "#444444", "ytick.color": "#252525",
    "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42,
})

names = list(models)
values = [models[name]["mae"] for name in names]
fig, ax = plt.subplots(figsize=(11.1, 5.1))
colors = ["#B4121B" if name == "Random Forest" else "#9BABB9" for name in names]
bars = ax.barh(names[::-1], values[::-1], color=colors[::-1], height=.7)
for bar, value in zip(bars, values[::-1]):
    ax.text(value + 7, bar.get_y() + bar.get_height() / 2,
            f"{value:.1f}".replace(".", ","), va="center", fontsize=14)
ax.set_xlim(0, 570)
ax.set_xlabel("MAE trên Validation (triệu đồng)")
ax.grid(axis="x", alpha=.16)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(figures / "validation_all_models_slide.pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)

matrix = np.array([models[name]["mae_by_band"] for name in names], dtype=float)
fig, ax = plt.subplots(figsize=(11.0, 5.1))
im = ax.imshow(matrix, cmap="Reds", norm=LogNorm(vmin=30, vmax=2000), aspect="auto")
ax.set_yticks(range(len(names)), names)
ax.set_xticks(range(3), ["< 500 triệu\n(n = 2.234)", "500 triệu – < 1 tỷ\n(n = 1.426)", "≥ 1 tỷ\n(n = 836)"])
ax.tick_params(length=0)
for i in range(matrix.shape[0]):
    for j in range(matrix.shape[1]):
        value = matrix[i, j]
        label = f"{value:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
        ax.text(j, i, label, ha="center", va="center", fontsize=14,
                color="white" if value > 500 else "#252525")
ax.set_xticks(np.arange(-.5, 3, 1), minor=True)
ax.set_yticks(np.arange(-.5, len(names), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=1.2)
ax.tick_params(which="minor", bottom=False, left=False)
for spine in ax.spines.values():
    spine.set_visible(False)
fig.tight_layout()
fig.savefig(figures / "error_all_models_slide.pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)
print("Built slide-only Validation figures from validation_error_by_price.json.")
