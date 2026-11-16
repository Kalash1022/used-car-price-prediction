"""Freeze an evaluation policy before collection and select unseen listing groups."""

from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import uuid

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.cross_validation import load_cv
from car_price_ml.data import ML_FIELDS, SAFE_ID, fingerprint, observed_time, prepare_data, sha256_file, verify_dataset, write_json
from car_price_ml.quality import read_rows


def checked_id(value):
    if not isinstance(value, str) or not SAFE_ID.fullmatch(value):
        raise ValueError("Invalid holdout/policy/dataset ID")
    return value


def verify_folder(identifier, kind, data_dir=Path("data")):
    folder = Path(data_dir).resolve() / "holdouts" / checked_id(identifier)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or manifest.get("kind") != kind or manifest.get("id") != identifier:
        raise ValueError("Unsupported or mismatched holdout manifest")
    for name, expected in manifest["artifacts"].items():
        relative = Path(name)
        if relative.is_absolute() or relative.drive or ".." in relative.parts or sha256_file(folder / relative) != expected:
            raise ValueError("Holdout artifact hash mismatch")
    return folder, manifest


def publish_manifest(staging, identifier, kind, fields):
    manifest = {"schema_version": 1, "id": identifier, "kind": kind, **fields,
                "artifacts": {path.relative_to(staging).as_posix(): sha256_file(path)
                              for path in sorted(staging.rglob("*")) if path.is_file()}}
    write_json(staging / "manifest.json", manifest)
    return manifest


def freeze_holdout(cv_id, data_dir=Path("data"), output_dir=Path("."), target_samples=100):
    if not isinstance(target_samples, int) or isinstance(target_samples, bool) or target_samples < 2:
        raise ValueError("target_samples must be an integer >= 2")
    data_dir, output_dir = Path(data_dir).resolve(), Path(output_dir).resolve()
    cv, plan, _ = load_cv(cv_id, output_dir)
    if verify_dataset(data_dir / "ml" / cv["dataset_id"])["fingerprint"] != cv["dataset_fingerprint"]:
        raise ValueError("Source CV dataset fingerprint mismatch")
    # Freeze every currently observed group, including rejected/out-of-scope records.
    known_folder = prepare_data(data_dir)
    known = verify_dataset(known_folder)
    observations = read_rows(known_folder / "observations.csv") + read_rows(known_folder / "excluded.csv")
    excluded = sorted({row["group_id"] for row in observations if row.get("group_id")})
    source_groups = {row["group_id"] for row in read_rows(data_dir / "ml" / cv["dataset_id"] / "observations.csv")}
    if not source_groups.issubset(excluded):
        raise ValueError("Current known dataset does not cover all source CV groups")
    candidate = next(candidate for candidate in cv["candidates"] if candidate["name"] == cv["selected_candidate"])
    identifier = "policy_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    policy = {"schema_version": 1, "policy_id": identifier, "cv_id": cv_id,
              "cv_manifest_sha256": sha256_file(output_dir / "experiments" / cv_id / "manifest.json"),
              "cv_config_fingerprint": cv["config_fingerprint"], "cv_fold_plan_fingerprint": cv["fold_plan_fingerprint"],
              "selected_candidate": candidate, "source_run_id": cv["source_run_id"],
              "known_dataset_id": known["dataset_id"], "known_dataset_fingerprint": known["fingerprint"],
              "known_observations": len(observations), "excluded_group_count": len(excluded),
              "excluded_groups_fingerprint": fingerprint(excluded),
              "frozen_at": datetime.now(timezone.utc).isoformat(), "target_samples": target_samples,
              "source": "bonbanh", "eligibility_policy": known["policy"],
              "data_pipeline_implementation_sha256": known["implementation_sha256"],
              "selection_order": ["crawl_time_utc", "observation_id"],
              "require_observed_after_freeze": True, "select_by_price_or_model_errors": False,
              "group_definition": "source/listing_id", "vehicle_matching_across_ids": False}
    root = data_dir / "holdouts"
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".building-policy-", dir=root) as temporary:
        staging = Path(temporary)
        write_json(staging / "policy.json", policy)
        write_json(staging / "excluded_groups.json", excluded)
        (staging / "known_dataset_manifest.json").write_bytes((known_folder / "manifest.json").read_bytes())
        manifest = publish_manifest(staging, identifier, "independent_holdout_policy", {
            "policy_fingerprint": fingerprint(policy), "known_dataset_id": known["dataset_id"],
            "target_samples": target_samples, "excluded_group_count": len(excluded)})
        staging.rename(root / identifier)
    return manifest


def load_policy(policy_id, data_dir=Path("data")):
    folder, manifest = verify_folder(policy_id, "independent_holdout_policy", data_dir)
    policy = json.loads((folder / "policy.json").read_text(encoding="utf-8"))
    excluded = json.loads((folder / "excluded_groups.json").read_text(encoding="utf-8"))
    if (policy["policy_id"] != policy_id or fingerprint(policy) != manifest["policy_fingerprint"]
            or len(excluded) != len(set(excluded)) or fingerprint(excluded) != policy["excluded_groups_fingerprint"]):
        raise ValueError("Holdout policy fingerprint mismatch")
    return policy, set(excluded)


def eligible_rows(policy_id, dataset_id, data_dir=Path("data")):
    policy, excluded = load_policy(policy_id, data_dir)
    folder = Path(data_dir).resolve() / "ml" / checked_id(dataset_id)
    manifest = verify_dataset(folder)
    if (manifest["policy"] != policy["eligibility_policy"] or
            manifest["implementation_sha256"] != policy["data_pipeline_implementation_sha256"]):
        raise ValueError("Holdout data preparation rules changed after policy freeze")
    rows = read_rows(folder / "observations.csv")
    cutoff = observed_time(policy["frozen_at"])
    eligible = [row for row in rows if row["source"] == policy["source"] and row["group_id"] not in excluded
                and observed_time(row["crawl_time"]) > cutoff]
    eligible.sort(key=lambda row: (observed_time(row["crawl_time"]), row["observation_id"]))
    if len({row["group_id"] for row in eligible}) != len(eligible):
        raise ValueError("Holdout candidates must contain one observation per group")
    return policy, manifest, eligible


def holdout_status(policy_id, dataset_id, data_dir=Path("data")):
    policy, _, rows = eligible_rows(policy_id, dataset_id, data_dir)
    return {"policy_id": policy_id, "dataset_id": dataset_id, "eligible_new_groups": len(rows),
            "target_samples": policy["target_samples"], "ready": len(rows) >= policy["target_samples"],
            "prices_or_errors_summarized": False}


def build_holdout(policy_id, dataset_id, data_dir=Path("data")):
    data_dir = Path(data_dir).resolve()
    policy, dataset, rows = eligible_rows(policy_id, dataset_id, data_dir)
    if len(rows) < policy["target_samples"]:
        raise ValueError(f"Only {len(rows)} unseen eligible groups; {policy['target_samples']} required")
    selected = rows[:policy["target_samples"]]
    identifier = "holdout_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    root = data_dir / "holdouts"
    with tempfile.TemporaryDirectory(prefix=".building-test-", dir=root) as temporary:
        staging = Path(temporary)
        atomic_csv(staging / "observations.csv", ML_FIELDS, selected)
        write_json(staging / "policy.json", policy)
        policy_folder = root / policy_id
        (staging / "excluded_groups.json").write_bytes((policy_folder / "excluded_groups.json").read_bytes())
        write_json(staging / "source_dataset_manifest.json", dataset)
        write_json(staging / "selection.json", {"observation_ids": [row["observation_id"] for row in selected],
            "group_ids": sorted(row["group_id"] for row in selected), "eligible_candidates": len(rows),
            "unused_candidates": len(rows) - len(selected), "selection_uses_prices_or_errors": False})
        manifest = publish_manifest(staging, identifier, "independent_holdout", {
            "policy_id": policy_id, "policy_fingerprint": fingerprint(policy), "cv_id": policy["cv_id"],
            "dataset_id": dataset_id, "dataset_fingerprint": dataset["fingerprint"], "samples": len(selected),
            "group_count": len(selected), "created_at": datetime.now(timezone.utc).isoformat(),
            "selected_rows_fingerprint": fingerprint(selected)})
        staging.rename(root / identifier)
    return manifest


def load_holdout(holdout_id, data_dir=Path("data")):
    folder, manifest = verify_folder(holdout_id, "independent_holdout", data_dir)
    policy = json.loads((folder / "policy.json").read_text(encoding="utf-8"))
    excluded = set(json.loads((folder / "excluded_groups.json").read_text(encoding="utf-8")))
    rows = read_rows(folder / "observations.csv")
    if (fingerprint(policy) != manifest["policy_fingerprint"] or fingerprint(rows) != manifest["selected_rows_fingerprint"]
            or fingerprint(sorted(excluded)) != policy["excluded_groups_fingerprint"]):
        raise ValueError("Holdout selection or policy fingerprint mismatch")
    if (len(rows) != manifest["samples"] or len(rows) != policy["target_samples"]
            or len({row["group_id"] for row in rows}) != len(rows)
            or any(row["group_id"] in excluded or row["source"] != policy["source"]
                   or observed_time(row["crawl_time"]) <= observed_time(policy["frozen_at"]) for row in rows)):
        raise ValueError("Holdout contains known groups or observations outside its frozen policy")
    return manifest, policy, rows
