"""Deterministic group holdouts, kept separate from immutable datasets."""

import json
import math
from pathlib import Path
import random

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import fingerprint, verify_dataset
from car_price_ml.quality import read_rows


PARTITIONS = ("train", "validation", "test")


def validate_split(rows, split):
    identifiers = [row["observation_id"] for row in rows]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Duplicate observation IDs")
    index = {row["observation_id"]: row for row in rows}
    seen, groups = set(), set()
    for partition in PARTITIONS:
        ids = split["partitions"][partition]
        if not ids or len(set(ids)) != len(ids) or seen.intersection(ids):
            raise ValueError("Partitions must be nonempty and disjoint")
        if not set(ids).issubset(index):
            raise ValueError("Split references unknown observations")
        current = {index[identifier]["group_id"] for identifier in ids}
        if groups.intersection(current):
            raise ValueError("A group occurs in multiple partitions")
        seen.update(ids)
        groups.update(current)
    if seen != set(identifiers):
        raise ValueError("Split must cover the dataset exactly")


def group_split(rows, seed=42, ratios=(0.70, 0.15, 0.15)):
    if len(ratios) != 3 or any(not math.isfinite(x) or x <= 0 for x in ratios) or not math.isclose(sum(ratios), 1):
        raise ValueError("Three positive ratios summing to one are required")
    grouped = {}
    for row in rows:
        if not row.get("group_id") or not row.get("observation_id"):
            raise ValueError("Each observation requires group_id and observation_id")
        grouped.setdefault(row["group_id"], []).append(row["observation_id"])
    keys = sorted(grouped)
    if len(keys) < 3:
        raise ValueError("At least three independent groups are required")
    random.Random(seed).shuffle(keys)
    sizes = [math.floor(len(keys) * ratio) for ratio in ratios]
    order = sorted(range(3), key=lambda i: (-(len(keys) * ratios[i] - sizes[i]), i))
    for i in order[:len(keys) - sum(sizes)]:
        sizes[i] += 1
    for i in range(3):
        if sizes[i] == 0:
            donor = max(range(3), key=lambda j: sizes[j])
            sizes[donor] -= 1
            sizes[i] = 1
    partitions, start = {}, 0
    for name, size in zip(PARTITIONS, sizes):
        partitions[name] = sorted(identifier for key in keys[start:start + size] for identifier in grouped[key])
        start += size
    split = {"schema_version": 1, "strategy": "group", "seed": seed, "ratios": list(ratios), "partitions": partitions}
    validate_split(rows, split)
    return split


def save_split(dataset_dir, data_dir=Path("data"), seed=42):
    dataset_dir = Path(dataset_dir)
    manifest = verify_dataset(dataset_dir)
    rows = read_rows(dataset_dir / "observations.csv")
    payload = {**group_split(rows, seed), "dataset_id": manifest["dataset_id"],
               "dataset_fingerprint": manifest["fingerprint"]}
    split_id = "group-" + fingerprint(payload)[:16]
    result = {"split_id": split_id, **payload}
    destination = Path(data_dir) / "splits" / (split_id + ".json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if json.loads(destination.read_text(encoding="utf-8")) != result:
            raise ValueError("Existing split differs from its expected contents")
    else:
        atomic_json(destination, result)
    return result, destination


def partition_rows(rows, split):
    validate_split(rows, split)
    index = {row["observation_id"]: row for row in rows}
    return {name: [index[identifier] for identifier in split["partitions"][name]] for name in PARTITIONS}


def validate_folds(rows, folds):
    identifiers = [row["observation_id"] for row in rows]
    if len(set(identifiers)) != len(identifiers) or len(folds) < 2:
        raise ValueError("CV requires unique observation IDs and at least two folds")
    index = {row["observation_id"]: row for row in rows}
    all_ids, validated = set(identifiers), set()
    for number, fold in enumerate(folds):
        training, validation = fold["train"], fold["validation"]
        train_ids, validation_ids = set(training), set(validation)
        if (fold["fold"] != number or not training or not validation
                or len(training) != len(train_ids) or len(validation) != len(validation_ids)
                or train_ids & validation_ids or train_ids | validation_ids != all_ids
                or validated & validation_ids):
            raise ValueError("CV folds must be disjoint, nonempty complements covering each observation once")
        train_groups = {index[identifier]["group_id"] for identifier in train_ids}
        if train_groups & {index[identifier]["group_id"] for identifier in validation_ids}:
            raise ValueError("A group occurs in both training and validation of a CV fold")
        validated.update(validation_ids)
    if validated != all_ids:
        raise ValueError("Each development observation must be validated exactly once")


def group_kfold(rows, n_splits=5, seed=42):
    """Balance group sizes across folds without looking at features or targets."""
    if not isinstance(n_splits, int) or isinstance(n_splits, bool) or n_splits < 2:
        raise ValueError("n_splits must be an integer >= 2")
    grouped = {}
    for row in rows:
        if not row.get("group_id") or not row.get("observation_id"):
            raise ValueError("Each observation requires group_id and observation_id")
        grouped.setdefault(row["group_id"], []).append(row["observation_id"])
    if len(grouped) < n_splits:
        raise ValueError("CV needs at least n_splits independent groups")
    keys = sorted(grouped)
    random.Random(seed).shuffle(keys)
    keys.sort(key=lambda key: -len(grouped[key]))
    assignments, sizes = [[] for _ in range(n_splits)], [0] * n_splits
    for key in keys:
        destination = min(range(n_splits), key=lambda i: (sizes[i], i))
        assignments[destination].extend(grouped[key])
        sizes[destination] += len(grouped[key])
    all_ids = {row["observation_id"] for row in rows}
    folds = [{"fold": i, "train": sorted(all_ids - set(ids)), "validation": sorted(ids)}
             for i, ids in enumerate(assignments)]
    validate_folds(rows, folds)
    return folds
