"""Derive a versioned development dataset excluding historical Test groups."""

from pathlib import Path
import shutil
import tempfile

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.data import (EXCLUDED_FIELDS, ML_FIELDS, fingerprint, git_commit,
                               sha256_file, verify_dataset, write_json)
from car_price_ml.holdout import checked_id
from car_price_ml.quality import read_rows, write_quality
from car_price_ml.usage import TEST_ROLES, check_usage, load_usage


def prepare_development(dataset_id, usage_id, review_id, data_dir=Path("data"), output_dir=Path(".")):
    checked_id(review_id)
    data_dir = Path(data_dir).resolve()
    source = data_dir / "ml" / checked_id(dataset_id)
    parent = verify_dataset(source)
    decision = check_usage(usage_id, dataset_id, "development", data_dir, output_dir, review_id)
    _, entries = load_usage(usage_id, data_dir)
    protected = {entry["group_id"] for entry in entries
                 if TEST_ROLES & {item["role"] for item in entry["memberships"]}}
    blocked = set(decision["blocked_groups"])
    accepted, excluded = [], read_rows(source / "excluded.csv")
    for row in read_rows(source / "observations.csv"):
        if row["group_id"] not in blocked:
            accepted.append(row)
        else:
            reason = "historical_test_group" if row["group_id"] in protected else "duplicate_candidate_linked_to_test"
            excluded.append({**row, "reasons": [reason], "validation_errors": []})
    excluded.sort(key=lambda item: item["observation_id"])
    sources = {item["path"]: (item, source / item["archived_path"]) for item in parent["inputs"]}
    references = [source / name for name in ("manifest.json", "observations.csv", "excluded.csv")]
    references += [data_dir / "reviews" / usage_id / name for name in ("manifest.json", "groups.json")]
    references += [data_dir / "reviews" / review_id / name for name in ("manifest.json", "duplicate_candidates.json")]
    for path in references:
        relative = path.relative_to(data_dir).as_posix()
        sources[relative] = ({"path": relative, "archived_path": "inputs/" + relative,
                              "sha256": sha256_file(path), "bytes": path.stat().st_size}, path)
    policy = {**parent["policy"], "development_filter": {
        "version": 1, "parent_dataset_id": dataset_id, "parent_fingerprint": parent["fingerprint"],
        "usage_id": usage_id, "review_id": review_id, "excluded_groups_fingerprint": fingerprint(sorted(blocked)),
        "historical_test_groups_removed": len(blocked & protected),
        "candidate_neighbor_groups_removed": len(blocked - protected), "automatic_vehicle_merges": False}}
    recipe = {key: parent[key] for key in ("ml_schema_version", "crawler_schema_version", "pipeline_version")}
    recipe.update(implementation_sha256=fingerprint({"development": sha256_file(__file__),
                                                    "parent": parent["implementation_sha256"]}),
                  policy=policy, inputs=[item for item, _ in sorted(sources.values(), key=lambda value: value[0]["path"])])
    digest = fingerprint(recipe)
    destination = data_dir / "ml" / ("used-cars-v1-" + digest[:16])
    if destination.exists():
        verify_dataset(destination)
        return destination
    with tempfile.TemporaryDirectory(prefix=".building-", dir=destination.parent) as temporary:
        staging = Path(temporary)
        for item, original in sources.values():
            target = staging / item["archived_path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, target)
            if sha256_file(target) != item["sha256"]:
                raise ValueError("Development source changed while freezing; retry")
        atomic_csv(staging / "observations.csv", ML_FIELDS, accepted)
        atomic_csv(staging / "excluded.csv", EXCLUDED_FIELDS, excluded)
        metadata = {**recipe, "dataset_id": destination.name, "fingerprint": digest, "git_commit": git_commit(),
                    "input_observations": parent["input_observations"], "accepted": len(accepted), "excluded": len(excluded),
                    "snapshot_ids": parent["snapshot_ids"],
                    "artifacts": {name: sha256_file(staging / name) for name in ("observations.csv", "excluded.csv")}}
        write_json(staging / "manifest.json", metadata)
        write_quality(staging)
        staging.rename(destination)
    return destination
