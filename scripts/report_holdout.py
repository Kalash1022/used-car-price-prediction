"""Reconstruct a frozen holdout's predictions for audit/plots; never fit models.

Run from the repository: python -m scripts.report_holdout --run-id REFIT_RUN_ID
"""

import argparse
from collections import Counter
import json
import os
from pathlib import Path

import numpy as np

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.artifacts import atomic_json
from car_price_ml.data import fingerprint, sha256_file
from car_price_ml.evaluation import regression_metrics, subgroup_metrics
from car_price_ml.holdout import load_holdout
from car_price_ml.refitting import load_refit, refit_predictions
from car_price_ml.training import unknown_categories


def report(run_id, data_dir=Path("data"), output_dir=Path(".")):
    metadata, bundle, _ = load_refit(run_id, output_dir)
    if not metadata["test_evaluated"]:
        raise ValueError("A frozen independent Test result is required before reporting")
    experiment = Path(output_dir) / "experiments" / run_id
    result_path = experiment / "evaluations" / "independent_test.json"
    if sha256_file(result_path) != metadata["holdout_result_sha256"]:
        raise ValueError("Frozen Test result hash mismatch")
    record = json.loads(result_path.read_text(encoding="utf-8"))
    result = record["result"]
    if record["fingerprint"] != fingerprint(result) or result["model_sha256"] != metadata["model_sha256"]:
        raise ValueError("Test result/model fingerprint mismatch")
    holdout, _, rows = load_holdout(metadata["holdout_id"], data_dir)
    actual = np.array([float(row["price"]) for row in rows])
    predictions = refit_predictions(bundle, rows)
    for name, values in predictions.items():
        if regression_metrics(actual, values) != result["scores"][name]["overall"]:
            raise ValueError("Reconstructed predictions do not reproduce frozen Test metrics")
    folder = experiment / "diagnostics"
    folder.mkdir(exist_ok=True)
    atomic_csv(folder / "test_predictions.csv", ("observation_id", "group_id", "brand", "model", "actual_price_vnd", *predictions),
               ({"observation_id": row["observation_id"], "group_id": row["group_id"], "brand": row["brand"], "model": row["model"],
                 "actual_price_vnd": actual[i], **{name: values[i] for name, values in predictions.items()}}
                for i, row in enumerate(rows)))
    selected = metadata["selected_model"]
    band_rows = [{"band": "below_500m" if value < 500_000_000 else "500m_to_1b" if value < 1_000_000_000
                  else "1b_to_2b" if value < 2_000_000_000 else "at_least_2b"} for value in actual]
    analysis = {"run_id": run_id, "holdout_id": holdout["id"], "selected_model": selected,
                "purpose": "post_evaluation_diagnostics_only", "refit_or_selection_performed": False,
                "frozen_test_metrics_reconstructed_exactly": True,
                "unseen_categories": unknown_categories(rows, bundle["preprocessing"]),
                "quality_flags": dict(Counter(flag for row in rows for flag in json.loads(row["quality_flags"]))),
                "by_true_price_band": subgroup_metrics(band_rows, actual, predictions[selected], "band"),
                "true_price_band_cutoffs_vnd": [500_000_000, 1_000_000_000, 2_000_000_000]}
    atomic_json(folder / "analysis.json", analysis)
    os.environ.setdefault("MPLCONFIGDIR", str((Path(output_dir) / "experiments" / ".matplotlib").resolve()))
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    actual_m, predicted_m = actual / 1_000_000, predictions[selected] / 1_000_000
    axes[0].scatter(actual_m, predicted_m, s=18, alpha=0.65)
    limits = [min(actual_m.min(), predicted_m.min()), max(actual_m.max(), predicted_m.max())]
    axes[0].plot(limits, limits, "--", color="gray")
    axes[0].set(xlabel="Actual asking price (million VND)", ylabel="Predicted price (million VND)")
    axes[1].scatter(predicted_m, predicted_m - actual_m, s=18, alpha=0.65)
    axes[1].axhline(0, linestyle="--", color="gray")
    axes[1].set(xlabel="Predicted price (million VND)", ylabel="Residual (million VND)")
    fig.suptitle(f"New listing-group holdout: {selected}, n={len(rows)}")
    fig.tight_layout()
    fig.savefig(folder / "test_diagnostics.png", dpi=150)
    plt.close(fig)
    names = list(predictions)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(names, [result["scores"][name]["overall"]["mae_million_vnd"] for name in names])
    ax.set(ylabel="MAE (million VND)", title=f"Frozen holdout, n={len(rows)}")
    fig.tight_layout()
    fig.savefig(folder / "test_mae.png", dpi=150)
    plt.close(fig)
    analysis["artifact_hashes"] = {path.name: sha256_file(path) for path in folder.iterdir() if path.is_file() and path.name != "analysis.json"}
    analysis["report_script_sha256"] = sha256_file(__file__)
    atomic_json(folder / "analysis.json", analysis)
    return analysis


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    args = parser.parse_args()
    print(json.dumps(report(args.run_id, args.data_dir, args.output_dir), ensure_ascii=False))
