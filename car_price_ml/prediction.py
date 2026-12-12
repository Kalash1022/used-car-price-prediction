"""Validate a used-car input and run the saved train-time preprocessing."""

from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from car_crawler.pipelines.normalizer import normalize_item
from car_price_ml.data import SAFE_ID, observation_features, observed_time
from car_price_ml.models.serialization import model_from_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.training import MATRIX_MODELS, MODEL_NAMES, load_run, unknown_categories


def prediction_record(raw, observed_at=None):
    if not isinstance(raw, dict):
        raise ValueError("Prediction input must be a JSON object")
    observed_at = observed_at or raw.get("valuation_time") or datetime.now(timezone.utc).isoformat()
    observed = observed_time(observed_at)
    item = normalize_item({**raw, "source": "prediction", "crawl_time": observed.isoformat()})
    if item["condition"] != "used" or item["seats"] is None or not 4 <= item["seats"] <= 9:
        raise ValueError("Prediction requires explicit condition=used and seats between 4 and 9")
    if item["year"] is None or not 1886 <= item["year"] <= observed.year:
        raise ValueError("Production year must be valid at the valuation time")
    supplied_mileage = raw.get("mileage") if raw.get("mileage") is not None else raw.get("mileage_raw")
    if supplied_mileage not in (None, "") and (item["mileage"] is None or item["mileage"] < 0):
        raise ValueError("Mileage must be a nonnegative kilometre value or missing")
    if raw.get("mileage_unit") and str(raw["mileage_unit"]).lower() not in ("km", "kmt", "kilometer", "kilometre"):
        raise ValueError("Prediction mileage must use kilometres")
    item.update(observation_features(item))
    return item


def predict(run_id, raw, output_dir=Path("."), observed_at=None, model_name=None):
    if not isinstance(run_id, str) or not SAFE_ID.fullmatch(run_id):
        raise ValueError("Invalid run ID")
    descriptor = json.loads((Path(output_dir) / "experiments" / run_id / "manifest.json").read_text(encoding="utf-8"))
    if descriptor.get("kind") == "cv_refit":
        from car_price_ml.refitting import load_refit
        metadata, bundle, _ = load_refit(run_id, output_dir)
    else:
        metadata, bundle, _ = load_run(run_id, output_dir)
    name = model_name or bundle["selected_model"]
    if name == "random_forest":
        raise ValueError("Run lịch sử chọn Random Forest đã bị bỏ; chọn --model decision_tree hoặc một model còn trong run")
    if name not in MODEL_NAMES or name not in bundle["models"]:
        raise ValueError("Requested model is not saved in this run")
    item = prediction_record(raw, observed_at)
    from car_price_ml.feature_policy_20261211 import apply_policy
    item = apply_policy(item, bundle["preprocessing"].get("input_policy"))
    model = model_from_payload(bundle["models"][name])
    if name in MATRIX_MODELS:
        matrix = Preprocessor.from_dict(bundle["preprocessing"]).transform([item])
        price = float(model.predict(matrix)[0] * bundle["target_scale_vnd"])
    else:
        price = float(model.predict([item])[0])
    if not np.isfinite(price) or price <= 0:
        raise ValueError("Model produced a nonpositive or nonfinite price; this input is not supported reliably")
    unknown = [field for field, count in unknown_categories([item], bundle["preprocessing"]).items() if count]
    output = {"run_id": run_id, "model": name, "target": "asking_price_vnd", "estimated_asking_price_vnd": round(price),
            "valuation_time": item["crawl_time"], "car_age": item["car_age"], "unseen_categories": unknown,
            "small_dataset_run": metadata["small_dataset_run"],
            "scope": bundle["scope"]}
    if item.get("engine_capacity_origin") == "reference_inference":
        output["engine_capacity_reference_inference"] = {"litres": float(item["engine_capacity_l"]),
                                                        "reference_id": item["engine_reference_id"]}
    if name in ("linear_regression", "ridge_regression"):
        output["linear_converged"] = bundle["models"][name]["state"].get("converged")
        output["ridge"] = bundle["models"][name]["state"]["params"]["ridge"]
    return output
