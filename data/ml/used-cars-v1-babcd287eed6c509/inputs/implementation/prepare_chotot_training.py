"""Freeze quality decisions and purpose-specific CSVs before Chotot training.

Uses identifiers and vehicle attributes, never prices or prediction errors, to
choose quarantine membership and the split. Existing datasets remain immutable.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import re
import shutil
import tempfile
import unicodedata

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.data import (EXCLUDED_FIELDS, ML_FIELDS, fingerprint, git_commit,
                               sha256_file, verify_dataset, write_json)
from car_price_ml.provenance import load_review
from car_price_ml.quality import read_rows, write_quality
from car_price_ml.splitting import PARTITIONS, partition_rows
from car_price_ml.usage import TEST_ROLES, load_usage
from scripts.export_split_csv import export_split_csv


PARENT = "used-cars-v1-516ac1b464ab4de2"
USAGE = "usage-2258f27cc67b6b06"
OLD_REVIEW = "listings-9536fa962b2bde91"
MANUAL_CONFLICTS = {
    "135200353": "source_model_mg4_but_title_mg5",
    "135991447": "source_gasoline_but_title_diesel",
    "135957968": "source_year_2025_but_title_2026",
}
KNOWN_CANDIDATES = ("7066310", "7027733", "7028153")
PREVIEWED_PRICE_IDS = ("128822552", "131395400")


def folded(value):
    return "".join(ch for ch in unicodedata.normalize("NFKD", str(value or "").lower())
                   if not unicodedata.combining(ch)).replace("đ", "d")


def compact(value):
    return re.sub(r"[^a-z0-9]", "", folded(value))


def vehicle_key(row):
    model = compact(row.get("model"))
    model = re.sub(r"(?:class|series)$", "", model)
    values = [compact(row.get("brand")), model]
    values.extend(compact(row.get(field)) for field in
                  ("year", "fuel", "transmission", "seats", "mileage", "location"))
    if not all(values) or float(row["mileage"]) <= 0 or model in ("dongkhac", "other"):
        return None
    return tuple(values)


def evidence(data_dir, rows):
    """Read frozen extraction evidence, checking original Chotot response hashes."""
    load_review(OLD_REVIEW, data_dir, "listing_source_review", "listings")
    # load_review checks the original review's full artifact hashes.
    old_path = data_dir / "reviews" / OLD_REVIEW / "source_evidence.json"
    old = json.loads(old_path.read_text(encoding="utf-8"))
    inventory_path = data_dir / "imports" / "chotot_archived_evidence_inventory.json"
    new = json.loads(inventory_path.read_text(encoding="utf-8"))
    by_identity = {("bonbanh", item["listing_id"]): item for item in old}
    by_identity.update({("chotot", item["listing_id"]): item for item in new})
    result = {}
    for row in rows:
        item = by_identity.get((row["source"], row["listing_id"]), {})
        if row["source"] == "chotot" and item:
            original = data_dir.parent / item["archived_response"]
            if sha256_file(original) != item["response_sha256"]:
                raise ValueError("Archived Chotot evidence changed")
        photos = set()
        for url in item.get("photo_urls", []):
            if row["source"] == "chotot":
                asset = url.split("/plain/")[-1].split("?")[0]
            else:
                asset = re.sub(r"/(?:m|l|s)_", "/", url.split("?")[0])
            photos.add(row["source"] + ":" + asset)
        uploader = item.get("account_key") or item.get("uploader_key")
        if not uploader and row.get("image") and row["source"] == "bonbanh":
            match = re.search(r"/uploads/users/(\d+)/", row["image"])
            uploader = fingerprint(match.group(1)) if match else None
        result[row["group_id"]] = {"photos": photos, "uploader": uploader}
    return result, [old_path, inventory_path, data_dir / "reviews" / OLD_REVIEW / "manifest.json"]


def candidates(rows, facts):
    bins = defaultdict(list)
    by_photo = defaultdict(list)
    for row in rows:
        key = vehicle_key(row)
        if key:
            bins[key].append(row)
        for asset in facts[row["group_id"]]["photos"]:
            by_photo[asset].append(row)
    pairs = {}

    def add(a, b, reason):
        if a["group_id"] == b["group_id"]:
            return
        keys = tuple(sorted((a["group_id"], b["group_id"])))
        item = pairs.setdefault(keys, {"groups": list(keys), "listings": sorted(
            [a["source"] + ":" + a["listing_id"], b["source"] + ":" + b["listing_id"]]),
            "reasons": []})
        if reason not in item["reasons"]:
            item["reasons"].append(reason)

    for values in by_photo.values():
        for a, b in combinations(values, 2):
            add(a, b, "shared_source_photo_asset")
    for values in bins.values():
        for a, b in combinations(values, 2):
            if a["source"] != b["source"]:
                add(a, b, "cross_source_exact_vehicle_attributes_and_positive_mileage")
            elif (facts[a["group_id"]]["uploader"] and
                  facts[a["group_id"]]["uploader"] == facts[b["group_id"]]["uploader"]):
                add(a, b, "same_source_uploader_and_exact_vehicle_attributes")
    return [pairs[key] for key in sorted(pairs)]


def immutable_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != payload:
            raise ValueError(f"Refusing to change frozen file: {path}")
    else:
        write_json(path, payload)


def prepare(dataset_id=PARENT, usage_id=USAGE, data_dir=Path("data")):
    data_dir = Path(data_dir).resolve()
    parent_dir = data_dir / "ml" / dataset_id
    parent = verify_dataset(parent_dir)
    usage, entries = load_usage(usage_id, data_dir)
    protected = {item["group_id"] for item in entries if TEST_ROLES.intersection(
        member["role"] for member in item["memberships"])}
    rows = read_rows(parent_dir / "observations.csv")
    facts, references = evidence(data_dir, rows)
    pairs = candidates(rows, facts)
    candidate_groups = {group for pair in pairs for group in pair["groups"]}
    accepted, quarantine, historical = [], [], []
    for row in rows:
        reasons = []
        if row["group_id"] in protected:
            historical.append({**row, "reasons": ["historical_test_group"], "validation_errors": []})
            continue
        if "older_vehicle_low_mileage" in json.loads(row.get("quality_flags") or "[]"):
            reasons.append("older_vehicle_low_mileage_needs_confirmation")
        if row["source"] == "bonbanh" and row["listing_id"] in KNOWN_CANDIDATES:
            reasons.append("previous_unresolved_duplicate_candidate")
        if row["group_id"] in candidate_groups:
            reasons.append("unresolved_duplicate_candidate")
        if compact(row.get("model")) in ("", "dongkhac", "other", "unknown"):
            reasons.append("unknown_model_family")
        if re.search(r"\bmiles?\b", folded(row.get("title"))):
            reasons.append("title_miles_but_mileage_unit_unconfirmed")
        if row["source"] == "chotot" and row["listing_id"] in MANUAL_CONFLICTS:
            reasons.append(MANUAL_CONFLICTS[row["listing_id"]])
        if reasons:
            quarantine.append({**row, "reasons": reasons, "validation_errors": []})
        else:
            accepted.append(row)
    if not accepted or len({row["group_id"] for row in accepted}) != len(accepted):
        raise ValueError("Expected one accepted observation per source listing group")
    policy = {"version": 1, "parent_dataset_id": dataset_id,
              "parent_fingerprint": parent["fingerprint"], "usage_id": usage_id,
              "protected_test_group_count": len(protected), "automatic_vehicle_merges": False,
              "decisions_use_price_or_prediction_errors": False,
              "quarantine_low_mileage_flags": True, "quarantine_unknown_model": True,
              "quarantine_title_miles": True, "manual_conflicts": MANUAL_CONFLICTS,
              "known_duplicate_listing_ids": list(KNOWN_CANDIDATES),
              "candidate_rules": ["shared_source_photo_asset", "same_uploader_and_exact_vehicle_attributes",
                                  "cross_source_exact_vehicle_attributes_and_positive_mileage"],
              "removed_group_ids": sorted(row["group_id"] for row in quarantine + historical),
              "split_policy": {"seed": 42, "ratios": [0.70, 0.15, 0.15],
                               "test_source": "chotot", "previously_previewed_price_ids": list(PREVIEWED_PRICE_IDS),
                               "test_type": "offline_source_holdout_not_precollection_temporal_test"}}
    decision = {"policy": policy, "candidate_pairs": pairs,
                "quarantine": [{"group_id": r["group_id"], "reasons": r["reasons"]} for r in quarantine]}
    policy_path = data_dir / "partitions" / ("chotot-policy-" + fingerprint(decision)[:16] + ".json")
    immutable_json(policy_path, decision)
    sources = {item["path"]: (item, parent_dir / item["archived_path"]) for item in parent["inputs"]}
    references += [parent_dir / name for name in ("manifest.json", "observations.csv", "excluded.csv")]
    references += [data_dir / "reviews" / usage_id / name for name in ("manifest.json", "groups.json")]
    references += [policy_path, Path(__file__).resolve()]
    for path in references:
        relative = path.relative_to(data_dir).as_posix() if path.is_relative_to(data_dir) else "implementation/prepare_chotot_training.py"
        sources[relative] = ({"path": relative, "archived_path": "inputs/" + relative,
                              "sha256": sha256_file(path), "bytes": path.stat().st_size}, path)
    recipe = {key: parent[key] for key in ("ml_schema_version", "crawler_schema_version", "pipeline_version")}
    recipe.update(implementation_sha256=fingerprint({"prepare": sha256_file(__file__), "parent": parent["implementation_sha256"]}),
                  policy={**parent["policy"], "training_quality_filter": policy},
                  inputs=[item for item, _ in sorted(sources.values(), key=lambda value: value[0]["path"])])
    digest = fingerprint(recipe)
    destination = data_dir / "ml" / ("used-cars-v1-" + digest[:16])
    if not destination.exists():
        with tempfile.TemporaryDirectory(prefix=".building-", dir=destination.parent) as temporary:
            staging = Path(temporary)
            for item, original in sources.values():
                target = staging / item["archived_path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(original, target)
                if sha256_file(target) != item["sha256"]:
                    raise ValueError("Input changed while freezing dataset")
            excluded = read_rows(parent_dir / "excluded.csv") + quarantine + historical
            atomic_csv(staging / "observations.csv", ML_FIELDS, accepted)
            atomic_csv(staging / "excluded.csv", EXCLUDED_FIELDS, sorted(excluded, key=lambda r: r["observation_id"]))
            write_json(staging / "manifest.json", {**recipe, "dataset_id": destination.name,
                "fingerprint": digest, "git_commit": git_commit(), "input_observations": parent["input_observations"],
                "accepted": len(accepted), "excluded": len(excluded), "snapshot_ids": parent["snapshot_ids"],
                "artifacts": {name: sha256_file(staging / name) for name in ("observations.csv", "excluded.csv")}})
            write_quality(staging)
            staging.rename(destination)
    else:
        verify_dataset(destination)
    # Freeze membership before fitting. All old Bonbanh observations were scored in
    # earlier diagnostics; only unscored Chotot groups can enter the new Test.
    keys = sorted(row["group_id"] for row in accepted)
    index = {row["group_id"]: row for row in accepted}
    eligible_test = [key for key in keys if index[key]["source"] == "chotot"
                     and index[key]["listing_id"] not in PREVIEWED_PRICE_IDS]
    rng = random.Random(42)
    rng.shuffle(eligible_test)
    n_train, n_test = round(len(keys) * 0.70), round(len(keys) * 0.15)
    if len(eligible_test) < n_test:
        raise ValueError("Not enough previously unscored Chotot Test groups")
    test_keys = set(eligible_test[:n_test])
    remaining = [key for key in keys if key not in test_keys]
    rng.shuffle(remaining)
    groups = {"train": remaining[:n_train], "validation": remaining[n_train:], "test": sorted(test_keys)}
    payload = {"schema_version": 1, "strategy": "group_source_holdout", "seed": 42,
               "ratios": [0.70, 0.15, 0.15], "dataset_id": destination.name, "dataset_fingerprint": digest,
               "policy": policy["split_policy"], "policy_file_sha256": sha256_file(policy_path),
               "partitions": {name: sorted(index[key]["observation_id"] for key in groups[name]) for name in PARTITIONS}}
    split_id = "group-" + fingerprint(payload)[:16]
    split = {"split_id": split_id, **payload}
    parts = partition_rows(accepted, split)
    if protected.intersection(row["group_id"] for row in accepted):
        raise ValueError("Historical Test leaked into development")
    split_path = data_dir / "splits" / (split_id + ".json")
    immutable_json(split_path, split)
    folder = data_dir / "partitions" / split_id
    folder.mkdir(parents=True, exist_ok=True)
    for filename, values, fields in (("quarantine.csv", quarantine, EXCLUDED_FIELDS),
                                     ("historical_evaluation.csv", historical, EXCLUDED_FIELDS),
                                     ("excluded.csv", read_rows(parent_dir / "excluded.csv"), EXCLUDED_FIELDS)):
        if not (folder / filename).exists():
            atomic_csv(folder / filename, fields, values)
    export_split_csv(split_path, data_dir, folder)
    summary = {"parent_dataset_id": dataset_id, "dataset_id": destination.name, "usage_id": usage_id,
               "split_id": split_id, "policy_path": str(policy_path.relative_to(data_dir)),
               "csv_folder": str(folder.relative_to(data_dir)), "parent_accepted": len(rows),
               "eligible_after_quality": len(accepted), "excluded_raw_observations": parent["excluded"],
               "historical_evaluation": len(historical), "quarantine": len(quarantine),
               "candidate_pairs": len(pairs), "quarantine_reason_counts": dict(Counter(
                   reason for row in quarantine for reason in row["reasons"])),
               "partitions": {name: {"rows": len(values), "by_source": dict(Counter(r["source"] for r in values))}
                              for name, values in parts.items()},
               "checks": {"partition_group_overlap": 0, "historical_test_in_development": 0,
                          "test_chotot_only": True, "decision_targets_used": False},
               "csv_sha256": {p.name: sha256_file(p) for p in sorted(folder.glob("*.csv"))}}
    immutable_json(folder / "purpose_manifest.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-id", default=PARENT)
    parser.add_argument("--usage-id", default=USAGE)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    print(json.dumps(prepare(args.dataset_id, args.usage_id, args.data_dir), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
