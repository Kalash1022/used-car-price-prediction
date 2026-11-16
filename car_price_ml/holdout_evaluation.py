"""Evaluate one frozen refit on its predeclared, unseen-group holdout."""

from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import fingerprint, sha256_file
from car_price_ml.holdout import load_holdout
from car_price_ml.refitting import load_refit, refit_scores


def evaluate_holdout(run_id, holdout_id, data_dir=Path("data"), output_dir=Path(".")):
    metadata, bundle, training = load_refit(run_id, output_dir)
    holdout, policy, rows = load_holdout(holdout_id, data_dir)
    if (policy["cv_id"] != metadata["cv_id"] or policy["selected_candidate"] != metadata["selected_candidate"]
            or policy["cv_manifest_sha256"] != metadata["source_cv_manifest_sha256"]
            or policy["cv_config_fingerprint"] != metadata["cv_config_fingerprint"]
            or policy["cv_fold_plan_fingerprint"] != metadata["cv_fold_plan_fingerprint"]):
        raise ValueError("Refit does not match the candidate frozen before holdout collection")
    excluded = set(json.loads((Path(data_dir) / "holdouts" / holdout_id / "excluded_groups.json").read_text(encoding="utf-8")))
    if not set(training["group_ids"]).issubset(excluded) or set(training["group_ids"]) & {row["group_id"] for row in rows}:
        raise ValueError("Refit training groups overlap holdout or were not excluded by its policy")
    destination = Path(output_dir) / "experiments" / run_id / "evaluations"
    destination.mkdir(parents=True, exist_ok=True)
    binding = {"run_id": run_id, "cv_id": metadata["cv_id"], "selected_candidate": metadata["selected_candidate"],
               "selected_model": metadata["selected_model"], "model_sha256": metadata["model_sha256"],
               "holdout_id": holdout_id, "holdout_manifest_sha256": sha256_file(Path(data_dir) / "holdouts" / holdout_id / "manifest.json"),
               "holdout_policy_fingerprint": holdout["policy_fingerprint"], "reselect_after_test": False}
    binding_path, result_path = destination / "frozen_policy.json", destination / "independent_test.json"
    if metadata["test_evaluated"] and metadata.get("holdout_id") != holdout_id:
        raise ValueError("This refit already has a frozen Test evaluation; use its saved result")
    if binding_path.exists():
        if json.loads(binding_path.read_text(encoding="utf-8")) != binding:
            raise ValueError("Evaluation is already bound to a different model/holdout")
    else:
        atomic_json(binding_path, binding)
        atomic_json(destination / "pre_test_manifest.json", metadata)
    if result_path.exists():
        record = json.loads(result_path.read_text(encoding="utf-8"))
        result = record["result"]
        if (record["fingerprint"] != fingerprint(result) or any(result.get(key) != value for key, value in binding.items())
                or (metadata["test_evaluated"] and sha256_file(result_path) != metadata.get("holdout_result_sha256"))):
            raise ValueError("Saved holdout evaluation fingerprint/reference mismatch")
    else:
        if metadata["test_evaluated"]:
            raise ValueError("Previously saved Test result is missing; refusing to evaluate again")
        result = {**binding, "partition": "independent_test", "n_samples": len(rows),
                  "evaluated_at": datetime.now(timezone.utc).isoformat(), "scores": refit_scores(bundle, rows),
                  "coverage": {field: dict(sorted(Counter(row.get(field) or "unknown" for row in rows).items()))
                               for field in ("source", "brand", "model", "year", "location", "fuel", "body_type")},
                  "group_definition": "source/listing_id", "unmatched_vehicles_across_ids_possible": True}
        atomic_json(result_path, {"result": result, "fingerprint": fingerprint(result)})
    metadata.update(test_evaluated=True, holdout_id=holdout_id, holdout_result_sha256=sha256_file(result_path),
                    frozen_evaluation_policy_sha256=sha256_file(binding_path))
    atomic_json(Path(output_dir) / "experiments" / run_id / "manifest.json", metadata)
    return result
