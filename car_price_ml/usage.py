"""Register historical group roles without scoring or fitting any model."""

from collections import Counter
import json
from pathlib import Path

from car_price_ml.data import fingerprint, observed_time, verify_dataset
from car_price_ml.provenance import json_bytes, load_review, publish_review
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows, validate_folds


KIND = "historical_group_usage"
TEST_ROLES = frozenset(("test_reserved", "test_exposed"))


def manifest_paths(root):
    if not root.exists():
        return []
    paths = []
    for folder in sorted(root.iterdir()):
        if folder.is_dir() and not folder.name.startswith("."):
            path = folder / "manifest.json"
            if not path.is_file():
                raise ValueError(f"Incomplete artifact directory: {folder.name}")
            paths.append(path)
    return paths


def load_reserved_candidates(path):
    """Validate an explicitly reserved candidate pool without reading its prices."""
    path = Path(path)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if (manifest.get("schema_version") != 1 or manifest.get("kind") != "reserved_test_candidates"
            or manifest.get("id") != path.parent.name):
        raise ValueError("Unsupported or mismatched reserved-test manifest")
    for name, expected in manifest.get("artifacts", {}).items():
        relative = Path(name)
        if (relative.is_absolute() or relative.drive or ".." in relative.parts
                or fingerprint_bytes((path.parent / relative).read_bytes()) != expected):
            raise ValueError("Reserved-test artifact hash mismatch")
    groups_path = path.parent / "groups.json"
    content = groups_path.read_bytes()
    if fingerprint_bytes(content) != manifest.get("groups_sha256"):
        raise ValueError("Reserved-test groups hash mismatch")
    rows = json.loads(content)
    if not isinstance(rows, list) or len(rows) != manifest.get("group_count"):
        raise ValueError("Reserved-test group count mismatch")
    identities, groups = set(), set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid reserved-test group")
        source, listing_id, group = row.get("source"), row.get("listing_id"), row.get("group_id")
        if not all(isinstance(value, str) and value for value in (source, listing_id, group)):
            raise ValueError("Reserved-test identity must be nonempty strings")
        if group != fingerprint([source, listing_id]) or (source, listing_id) in identities or group in groups:
            raise ValueError("Duplicate or invalid reserved-test identity")
        identities.add((source, listing_id))
        groups.add(group)
    return manifest, rows


def assert_not_reserved(rows, data_dir=Path("data")):
    """Reject reserved candidate groups from a development operation."""
    reserved = set()
    for path in manifest_paths(Path(data_dir) / "reserved_tests"):
        _, entries = load_reserved_candidates(path)
        reserved.update(row["group_id"] for row in entries)
    overlap = reserved & {row.get("group_id") for row in rows}
    if overlap:
        raise ValueError(f"Development rows contain {len(overlap)} reserved test candidate groups")


def build_usage(data_dir=Path("data"), output_dir=Path(".")):
    """Discover all completed datasets/runs/CVs/policies/holdouts in these roots.

    Every Test reservation is protected, even if no evaluation is recorded.
    The snapshot describes only artifacts present at build time; rebuild it
    after collecting data or creating runs. Partial directories are an error.
    """
    data_dir, output_dir = Path(data_dir).resolve(), Path(output_dir).resolve()
    files, groups, datasets, experiments, holdouts = {}, {}, {}, {}, {}
    unidentified = 0

    def capture(path, root, namespace):
        path = Path(path)
        name = "inputs/" + namespace + "/" + path.relative_to(root).as_posix()
        content = path.read_bytes()
        if name in files and files[name] != content:
            raise ValueError("Source changed while building usage ledger; retry")
        files[name] = content
        return content

    def register(row, role, reference):
        group = row["group_id"]
        identity = (row.get("source"), row.get("listing_id"))
        entry = groups.setdefault(group, {"group_id": group, "source": identity[0], "listing_id": identity[1],
                                          "first_seen_at": None, "last_seen_at": None, "memberships": set()})
        if identity[0] and entry["source"] and (entry["source"], entry["listing_id"]) != identity:
            raise ValueError("A group has conflicting source/listing identities")
        if identity[0]:
            if group != fingerprint(list(identity)):
                raise ValueError("Group does not match source/listing fingerprint")
            entry.update(source=identity[0], listing_id=identity[1])
        if row.get("crawl_time"):
            value = observed_time(row["crawl_time"]).isoformat()
            entry["first_seen_at"] = min(entry["first_seen_at"] or value, value)
            entry["last_seen_at"] = max(entry["last_seen_at"] or value, value)
        entry["memberships"].add((role, reference))

    for folder in sorted((data_dir / "ml").iterdir()) if (data_dir / "ml").exists() else ():
        if not folder.is_dir() or folder.name.startswith("."):
            continue
        manifest = verify_dataset(folder)
        if manifest["dataset_id"] != folder.name:
            raise ValueError("Dataset directory/ID mismatch")
        capture(folder / "manifest.json", data_dir, "data")
        partitions = {}
        for filename, role in (("observations.csv", "seen_accepted"), ("excluded.csv", "seen_excluded")):
            content = capture(folder / filename, data_dir, "data")
            if fingerprint_bytes(content) != manifest["artifacts"][filename]:
                raise ValueError("Dataset changed while building usage ledger")
            partitions[filename] = read_rows(folder / filename)
            for row in partitions[filename]:
                if not row.get("group_id"):
                    if filename == "observations.csv":
                        raise ValueError("Accepted observation is missing group identity")
                    unidentified += 1
                    continue
                register(row, role, "dataset:" + folder.name)
        datasets[folder.name] = (manifest, partitions["observations.csv"])
    if not datasets:
        raise ValueError("No datasets available to register")

    for path in manifest_paths(output_dir / "experiments"):
        metadata = json.loads(capture(path, output_dir, "output"))
        identifier = path.parent.name
        kind = metadata.get("kind")
        dataset_id = metadata["dataset_id"]
        dataset_manifest, rows = datasets[dataset_id]
        if metadata["dataset_fingerprint"] != dataset_manifest["fingerprint"]:
            raise ValueError("Experiment/dataset fingerprint mismatch")
        index = {row["observation_id"]: row for row in rows}

        def checked_json(name, expected):
            content = capture(path.parent / name, output_dir, "output")
            if fingerprint_bytes(content) != expected:
                raise ValueError("Experiment usage artifact hash mismatch")
            return json.loads(content)

        if kind == "cv_refit":
            if metadata["run_id"] != identifier:
                raise ValueError("Run ID mismatch")
            ids = checked_json("training_ids.json", metadata["training_ids_sha256"])
            fit_rows = [index[value] for value in ids["observation_ids"]]
            if (len(fit_rows) != metadata["fit_samples"]
                    or len(set(ids["observation_ids"])) != len(fit_rows)
                    or {row["group_id"] for row in fit_rows} != set(ids["group_ids"])):
                raise ValueError("Refit training group references mismatch")
            if set(ids["group_ids"]) & set(ids["excluded_original_test_groups"]):
                raise ValueError("Refit training overlaps reserved Test")
            for row in fit_rows:
                register(row, "development", "run:" + identifier)
            excluded = [index[value] for value in ids["excluded_original_test_ids"]]
            if {row["group_id"] for row in excluded} != set(ids["excluded_original_test_groups"]):
                raise ValueError("Refit excluded Test references mismatch")
            for row in excluded:
                register(row, "test_reserved", "run:" + identifier)
        elif kind == "group_cross_validation":
            if metadata["cv_id"] != identifier:
                raise ValueError("CV ID mismatch")
            plan = checked_json("folds.json", metadata["artifacts"]["folds.json"])
            if fingerprint(plan) != metadata["fold_plan_fingerprint"]:
                raise ValueError("CV plan fingerprint mismatch")
            excluded = set(plan["excluded_ids"])
            development = [row for row in rows if row["observation_id"] not in excluded]
            validate_folds(development, plan["folds"])
            if (len(development) != metadata["development_samples"] or not excluded.issubset(index)
                    or {index[value]["group_id"] for value in excluded} != set(plan["excluded_groups"])
                    or {row["group_id"] for row in development} & set(plan["excluded_groups"])):
                raise ValueError("CV Test exclusion references mismatch")
            for row in development:
                register(row, "development", "cv:" + identifier)
            for value in excluded:
                register(index[value], "test_reserved", "cv:" + identifier)
        elif kind is None and metadata.get("schema_version") == 1 and "split_sha256" in metadata:
            if metadata["run_id"] != identifier:
                raise ValueError("Run ID mismatch")
            split = checked_json("splits.json", metadata["split_sha256"])
            for partition, part in partition_rows(rows, split).items():
                role = "test_reserved" if partition == "test" else partition
                for row in part:
                    register(row, role, "run:" + identifier)
                if partition == "test":
                    # A written result also counts if interruption preceded metadata update.
                    results = sorted((path.parent / "evaluations").glob("test_*.json"))
                    if metadata["test_evaluated"] and not results:
                        raise ValueError("Previously evaluated Test result is missing")
                    for result in results:
                        value = json.loads(capture(result, output_dir, "output"))
                        if value["run_id"] != identifier or value["partition"] != "test":
                            raise ValueError("Test evaluation reference mismatch")
                    if metadata["test_evaluated"] or results:
                        for row in part:
                            register(row, "test_exposed", "run:" + identifier)
        else:
            raise ValueError(f"Unsupported experiment kind for usage ledger: {identifier}")
        experiments[identifier] = metadata

    from car_price_ml.holdout import load_holdout, load_policy
    for path in manifest_paths(data_dir / "holdouts"):
        raw = json.loads(path.read_text(encoding="utf-8"))
        identifier = path.parent.name
        if raw["kind"] == "independent_holdout_policy":
            policy, excluded = load_policy(identifier, data_dir)
            for group in excluded:
                register({"group_id": group}, "known_before_holdout", "policy:" + identifier)
        elif raw["kind"] == "independent_holdout":
            _, policy, rows = load_holdout(identifier, data_dir)
            holdouts[identifier] = rows
            for row in rows:
                register(row, "test_reserved", "holdout:" + identifier)
        else:
            raise ValueError("Unsupported holdout kind for usage ledger")
        capture(path, data_dir, "data")
        for name in raw["artifacts"]:
            content = capture(path.parent / name, data_dir, "data")
            if fingerprint_bytes(content) != raw["artifacts"][name]:
                raise ValueError("Holdout changed while building usage ledger")

    for path in manifest_paths(data_dir / "reserved_tests"):
        manifest, rows = load_reserved_candidates(path)
        capture(path, data_dir, "data")
        content = capture(path.parent / "groups.json", data_dir, "data")
        if fingerprint_bytes(content) != manifest["groups_sha256"]:
            raise ValueError("Reserved-test groups changed while building usage ledger")
        for row in rows:
            register(row, "test_reserved", "reserved_candidates:" + manifest["id"])

    for identifier, metadata in experiments.items():
        if metadata.get("kind") != "cv_refit":
            continue
        path = output_dir / "experiments" / identifier / "evaluations" / "independent_test.json"
        if metadata["test_evaluated"] and not path.is_file():
            raise ValueError("Previously evaluated independent Test result is missing")
        if path.is_file():
            content = capture(path, output_dir, "output")
            record = json.loads(content)
            result = record["result"]
            if (record["fingerprint"] != fingerprint(result) or result["run_id"] != identifier
                    or (metadata["test_evaluated"] and (fingerprint_bytes(content) != metadata["holdout_result_sha256"]
                        or result["holdout_id"] != metadata["holdout_id"]))):
                raise ValueError("Independent Test evaluation reference/hash mismatch")
            for row in holdouts[result["holdout_id"]]:
                register(row, "test_exposed", "run:" + identifier)

    entries = []
    for entry in sorted(groups.values(), key=lambda item: item["group_id"]):
        entry["memberships"] = [{"role": role, "reference": ref} for role, ref in sorted(entry["memberships"])]
        entries.append(entry)
    roles = Counter(role for entry in entries for role in {value["role"] for value in entry["memberships"]})
    conflicts = [entry["group_id"] for entry in entries
                 if TEST_ROLES & {x["role"] for x in entry["memberships"]}
                 and {"train", "validation", "development"} & {x["role"] for x in entry["memberships"]}]
    summary = {"groups": len(entries), "datasets": len(datasets), "experiments": len(experiments),
               "holdouts": len(holdouts), "groups_by_role": dict(sorted(roles.items())),
               "unidentified_excluded_rows_across_versions": unidentified,
               "development_test_conflicts": conflicts}
    files.update({"groups.json": json_bytes(entries), "summary.json": json_bytes(summary),
                  "implementation/usage.py": Path(__file__).read_bytes(),
                  "implementation/provenance.py": Path(__file__).with_name("provenance.py").read_bytes()})
    files["report.md"] = ("# Sổ nhóm đã sử dụng\n\n" + json.dumps(summary, ensure_ascii=False, indent=2)
        + "\n\nBảo vệ mọi nhóm Test đã dành riêng hoặc đã xem. Nhóm đã thấy không đủ điều kiện làm Test mới.\n"
        + "Snapshot chỉ bao phủ artifact có mặt trong các thư mục đã quét; cần dựng lại sau mỗi lần thu thập/thực nghiệm.\n"
        + "Nhóm vẫn theo source/listing_id; báo cáo ứng viên đăng lại cần rà soát trước khi gộp.\n").encode("utf-8")
    return publish_review(data_dir, KIND, "usage", {"summary": summary, "group_definition": "source/listing_id",
                          "discovery": ["data/ml/*", "output/experiments/*", "data/holdouts/*", "data/reserved_tests/*"],
                          "fits_or_scores_models": False}, files)


def fingerprint_bytes(value):
    import hashlib
    return hashlib.sha256(value).hexdigest()


def load_usage(usage_id, data_dir=Path("data")):
    folder, manifest = load_review(usage_id, data_dir, KIND, "usage")
    entries = json.loads((folder / "groups.json").read_text(encoding="utf-8"))
    if len({entry["group_id"] for entry in entries}) != len(entries) or len(entries) != manifest["summary"]["groups"]:
        raise ValueError("Usage ledger has duplicate groups or mismatched counts")
    return manifest, entries


def check_usage(usage_id, dataset_id, purpose, data_dir=Path("data"), output_dir=Path("."), review_id=None):
    if purpose not in ("development", "fresh-test"):
        raise ValueError("Purpose must be development or fresh-test")
    usage, entries = load_usage(usage_id, data_dir)
    # Do not silently accept a ledger which predates new/changed experiments or Tests.
    current = {}
    for root, namespace, subdir in ((Path(output_dir).resolve(), "output", "experiments"),
                                    (Path(data_dir).resolve(), "data", "holdouts"),
                                    (Path(data_dir).resolve(), "data", "reserved_tests")):
        for path in manifest_paths(root / subdir):
            if subdir == "reserved_tests":
                load_reserved_candidates(path)
            name = "inputs/" + namespace + "/" + path.relative_to(root).as_posix()
            current[name] = fingerprint_bytes(path.read_bytes())
            if namespace == "output":
                results = list((path.parent / "evaluations").glob("test_*.json"))
                independent = path.parent / "evaluations" / "independent_test.json"
                if independent.is_file():
                    results.append(independent)
                for result in results:
                    name = "inputs/output/" + result.relative_to(root).as_posix()
                    current[name] = fingerprint_bytes(result.read_bytes())
    saved = {name: digest for name, digest in usage["artifacts"].items()
             if ((name.endswith("/manifest.json") and name.startswith(("inputs/output/experiments/", "inputs/data/holdouts/", "inputs/data/reserved_tests/")))
                 or (name.startswith("inputs/output/experiments/") and "/evaluations/" in name))}
    if current != saved:
        raise ValueError("Usage ledger is stale: experiment/holdout registry changed; run build-usage first")
    from car_price_ml.holdout import checked_id
    folder = Path(data_dir) / "ml" / checked_id(dataset_id)
    dataset = verify_dataset(folder)
    rows = read_rows(folder / "observations.csv")
    known = {entry["group_id"]: {value["role"] for value in entry["memberships"]} for entry in entries}
    protected = {group for group, roles in known.items() if purpose == "fresh-test" or TEST_ROLES & roles}
    if review_id:
        from car_price_ml.listing_review import candidate_quarantine, load_listing_review
        review, candidates = load_listing_review(review_id, data_dir)
        if (review["usage_id"] != usage_id or review["dataset_id"] != dataset_id
                or review["dataset_fingerprint"] != dataset["fingerprint"]):
            raise ValueError("Listing review is not bound to this ledger/dataset")
        protected = candidate_quarantine(candidates, protected)
    blocked = sorted({row["group_id"] for row in rows if row["group_id"] in protected})
    return {"usage_id": usage_id, "dataset_id": dataset_id, "purpose": purpose, "samples": len(rows),
            "review_id": review_id, "blocked_groups": blocked, "blocked_group_count": len(blocked), "allowed": not blocked,
            "note": "Preflight only; a fresh Test also requires a policy frozen before collection. Rebuild stale ledgers."}
