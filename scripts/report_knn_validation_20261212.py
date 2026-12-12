"""Describe the saved KNN Validation predictions; do not refit or score Test."""

from collections import Counter
import json
from pathlib import Path

import numpy as np

from car_price_ml.data import sha256_file, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.quality import read_rows
from car_price_ml.usage import assert_not_reserved


RUN = "20261212T160922_73519366"
EXPERIMENT = Path("experiments") / RUN
PARTITION = Path("data/partitions/group-3a65f6f44dbb8282-retrospective-v3")
COMPARISON = Path("reports/model_assessment_20261212/summary.json")
OUTPUT = Path("reports/knn_assessment_20261212")


def describe(actual, estimated):
    error = estimated - actual
    absolute = np.abs(error)
    return {**regression_metrics(actual, estimated),
            "median_ae_million_vnd": float(np.median(absolute) / 1e6),
            "p90_ae_million_vnd": float(np.quantile(absolute, 0.9) / 1e6),
            "mean_signed_error_million_vnd": float(np.mean(error) / 1e6),
            "within_10_percent": int(np.sum(absolute <= 0.10 * actual)),
            "within_20_percent": int(np.sum(absolute <= 0.20 * actual))}


def groups(rows, actual, estimated, masks):
    result = {}
    for name, mask in masks.items():
        if np.any(mask):
            result[name] = describe(actual[mask], estimated[mask])
    return result


def main():
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    meta = json.loads((EXPERIMENT / "manifest.json").read_text(encoding="utf-8"))
    split = json.loads((EXPERIMENT / "splits.json").read_text(encoding="utf-8"))
    export = json.loads((PARTITION / "manifest.json").read_text(encoding="utf-8"))
    if (sha256_file(EXPERIMENT / "splits.json") != meta["split_sha256"]
            or sha256_file(PARTITION / "validation.csv") != export["artifacts"]["validation.csv"]
            or export["split_id"] != split["split_id"] or export["dataset_id"] != meta["dataset_id"]
            or export["dataset_fingerprint"] != meta["dataset_fingerprint"]):
        raise ValueError("Validation dataset or split fingerprint mismatch")
    rows = read_rows(PARTITION / "validation.csv")
    predicted_rows = read_rows(EXPERIMENT / "validation_predictions.csv")
    keyed = {row["observation_id"]: row for row in predicted_rows}
    ids = [row["observation_id"] for row in rows]
    if len(keyed) != len(predicted_rows) or len(set(ids)) != len(ids) or set(ids) != set(split["partitions"]["validation"]) or set(ids) != set(keyed):
        raise ValueError("Validation observation IDs differ or are duplicated")
    assert_not_reserved(rows)
    for row in rows:
        saved = keyed[row["observation_id"]]
        if saved["group_id"] != row["group_id"] or float(saved["actual_price_vnd"]) != float(row["price"]):
            raise ValueError("Validation group or target mismatch")
    actual = np.array([float(row["price"]) for row in rows])
    predicted = np.array([float(keyed[row["observation_id"]]["knn"]) for row in rows])
    overall = describe(actual, predicted)
    original = meta["validation_scores"]["knn"]["overall"]
    if not np.isclose(overall["mae_vnd"], original["mae_vnd"], rtol=1e-12, atol=1e-6):
        raise ValueError("Saved Validation predictions differ from training metric")
    bands = {"under_500m": actual < 500e6,
             "500m_to_under_1b": (actual >= 500e6) & (actual < 1e9),
             "1b_or_above": actual >= 1e9}
    missing = np.array([not str(row.get("mileage") or "").strip() for row in rows])
    counts = Counter(row["brand"] or "(unknown)" for row in rows)
    brand_masks = {brand: np.array([(row["brand"] or "(unknown)") == brand for row in rows])
                   for brand, count in counts.items() if count >= 50}
    reference = json.loads(COMPARISON.read_text(encoding="utf-8"))
    if reference["dataset_id"] != meta["dataset_id"] or reference["split_id"] != split["split_id"]:
        raise ValueError("Comparison uses a different dataset or split")
    summary = {"run_id": RUN, "dataset_id": meta["dataset_id"], "split_id": split["split_id"],
               "partition": "validation", "test_evaluated": False, "overall": overall,
               "by_price_band": groups(rows, actual, predicted, bands),
               "by_mileage": groups(rows, actual, predicted, {"missing": missing, "present": ~missing}),
               "by_brand_minimum_50": groups(rows, actual, predicted, brand_masks),
               "same_validation_reference": {name: reference["overall"][name]
                                             for name in ("grouped_median", "linear_log_lr012", "tree_depth49")},
               "validation_csv_sha256": sha256_file(PARTITION / "validation.csv"),
               "predictions_sha256": sha256_file(EXPERIMENT / "validation_predictions.csv"),
               "limits": ["Validation has been used repeatedly for development and is not independent.",
                          "Source Test and reserved candidates were not scored.",
                          "Prices are asking prices; correlation by group is not proof of cause."]}
    OUTPUT.mkdir(parents=True)
    write_json(OUTPUT / "summary.json", summary)
    print(json.dumps({key: summary[key] for key in ("overall", "by_price_band", "by_mileage", "same_validation_reference")}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
