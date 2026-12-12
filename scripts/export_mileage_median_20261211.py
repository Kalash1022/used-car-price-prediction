"""Export an inspectable mileage-imputation view for the preserved development split.

The source mileage remains untouched. This view is not a model input dataset:
the regular Preprocessor must fit its own median on the actual training split.
"""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import tempfile


DATASET_ID = "used-cars-v1-d35c47b5b4f3a7ac"
FIELDS = ("observation_id", "group_id", "partition", "mileage", "mileage_original",
          "mileage_status", "mileage_missing", "mileage_for_model", "mileage_imputation_method")


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def load_partition(path, expected_partition):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"Empty partition: {path}")
    ids, groups = set(), set()
    for row in rows:
        observation_id, group = row["observation_id"], row["group_id"]
        if not observation_id or observation_id in ids or not group:
            raise ValueError("Missing/duplicate observation ID or missing group ID")
        ids.add(observation_id)
        groups.add(group)
        if row["partition"] != expected_partition:
            raise ValueError("Unexpected partition in source CSV")
        missing = row["mileage"] == ""
        if row["mileage_missing"] != str(int(missing)):
            raise ValueError("mileage_missing does not match source mileage")
        if row["mileage_status"] in ("conflict", "zero_unverified") and not missing:
            raise ValueError("Unverified/conflicting mileage must be missing")
        if not missing:
            value = float(row["mileage"])
            if not math.isfinite(value) or value < 0:
                raise ValueError("Mileage must be finite and nonnegative")
    return rows, ids, groups


def export(source, output):
    manifest_path = source / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("dataset_id") != DATASET_ID:
        raise ValueError("Unexpected source dataset")
    for filename in ("train.csv", "validation.csv"):
        if digest(source / filename) != manifest["artifacts"][filename]:
            raise ValueError(f"Source hash mismatch: {filename}")
    train, train_ids, train_groups = load_partition(source / "train.csv", "train")
    validation, validation_ids, validation_groups = load_partition(source / "validation.csv", "validation")
    if train_ids & validation_ids or train_groups & validation_groups:
        raise ValueError("Train and validation identities or groups overlap")
    values = [float(row["mileage"]) for row in train if row["mileage"] != ""]
    if not values:
        raise ValueError("No observed mileage in training data")
    median = statistics.median(values)
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mileage-", dir=output.parent) as temporary:
        staging = Path(temporary)
        counts = {}
        for name, rows in (("train", train), ("validation", validation)):
            imputed = 0
            with (staging / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=FIELDS)
                writer.writeheader()
                for row in rows:
                    missing = row["mileage"] == ""
                    imputed += int(missing)
                    result = {field: row.get(field, "") for field in FIELDS}
                    result["mileage_for_model"] = median if missing else row["mileage"]
                    result["mileage_imputation_method"] = "train_global_median" if missing else "observed"
                    writer.writerow(result)
            counts[name] = {"rows": len(rows), "missing_imputed": imputed, "observed": len(rows) - imputed}
        summary = {
            "dataset_id": DATASET_ID, "source_manifest_sha256": digest(manifest_path),
            "source_sha256": {name: digest(source / name) for name in ("train.csv", "validation.csv")},
            "output_sha256": {name: digest(staging / name) for name in ("train.csv", "validation.csv")},
            "method": "global median of nonmissing training mileage, kilometres",
            "median_fit_partition": "train", "train_nonmissing_count": len(values), "median_km": median,
            "partitions": counts,
            "notes": ["Mileage is an imputation, not an observation; original fields remain unchanged.",
                      "This is an inspectable view, not an input to training or prediction.",
                      "If the training split changes, refit the median on that split; do not reuse this value.",
                      "Train/validation have prior model exposure; no independent test is included."],
        }
        (staging / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (staging / "README.txt").write_text(
            "VIEW ONLY: mileage_for_model is estimated for mileage_missing=1; mileage is the original field.\n"
            "Do not use this view as input to training: preprocessing computes a fresh Train-only median.\n"
            "No independent Test is included. See summary.json for counts, median and source hashes.\n", encoding="utf-8")
        staging.rename(output)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/ml") / DATASET_ID)
    parser.add_argument("--output", type=Path, default=Path("data/derived") / (DATASET_ID + "-mileage-median"))
    args = parser.parse_args()
    print(json.dumps(export(args.source, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
