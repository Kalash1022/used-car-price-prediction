"""Build immutable, content-addressed ML datasets from crawler raw snapshots."""

import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from car_crawler.core.response import Response
from car_crawler.parsers.bonbanh_parser import BonBanhParser
from car_crawler.parsers.common import ParseError, html
from car_crawler.pipelines.csv_writer import atomic_csv
from car_crawler.pipelines.normalizer import SCHEMA, SCHEMA_VERSION, normalize_item
from car_crawler.pipelines.validator import validate_item
from car_crawler.utils.url import normalize_url


ML_SCHEMA_VERSION = 1
PIPELINE_VERSION = 2
LOCAL_TIMEZONE = timezone(timedelta(hours=7))
SAFE_ID = re.compile(r"[A-Za-z0-9_-]+")
ML_FIELDS = (*SCHEMA, "snapshot_id", "observation_id", "group_id", "first_seen_at",
             "car_age", "mileage_per_year", "mileage_missing", "engine_capacity_status",
             "source_file", "source_row", "response_file", "quality_flags")
EXCLUDED_FIELDS = (*ML_FIELDS, "reasons", "validation_errors")
POLICY = {"condition": "used", "min_seats": 4, "max_seats": 9,
          "deduplication": "latest_eligible_observation_per_source_listing",
          "timezone": "UTC+07:00", "low_mileage_min_age": 2,
          "low_mileage_below_km": 1000}


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def fingerprint(value):
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def observed_time(value):
    """Require an actual offset-aware observation; never substitute today's date."""
    if not isinstance(value, str):
        raise ValueError("crawl_time must be an offset-aware ISO 8601 timestamp")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError("crawl_time must include a timezone offset")
    return result.astimezone(LOCAL_TIMEZONE)


def observation_features(item):
    observed = observed_time(item.get("crawl_time"))
    if not isinstance(item.get("year"), int) or isinstance(item.get("year"), bool):
        raise ValueError("year must be an integer")
    age = observed.year - item["year"]
    if age < 0:
        raise ValueError("year is after observation year")
    mileage = item.get("mileage")
    return {"car_age": age, "mileage_missing": int(mileage is None),
            "mileage_per_year": mileage / age if mileage is not None and age > 0 else None,
            "engine_capacity_status": "not_applicable" if item.get("fuel") == "electric" else
                "known" if item.get("engine_capacity_l") is not None else "missing"}


def implementation_hash():
    root = Path(__file__).resolve().parent.parent
    names = ("car_price_ml/data.py", "car_price_ml/quality.py", "car_crawler/pipelines/vehicle.py",
             "car_crawler/pipelines/normalizer.py", "car_crawler/pipelines/validator.py",
             "car_crawler/pipelines/csv_writer.py", "car_crawler/parsers/bonbanh_parser.py",
             "car_crawler/parsers/common.py", "car_crawler/core/response.py",
             "car_crawler/utils/text.py", "car_crawler/utils/url.py")
    # Git can change LF/CRLF on Windows without changing Python's source semantics.
    return fingerprint({name: hashlib.sha256((root / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                        for name in names})


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parent.parent,
                              capture_output=True, text=True, check=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


class RawReader:
    def __init__(self, data_dir):
        self.root = Path(data_dir).resolve()
        self.inputs = {}
        self.spec_path = self.root / "enrichments" / "vehicle_specs_chotot_20261123.json"
        self.specs = (json.loads(self.spec_path.read_text(encoding="utf-8"))["entries"]
                      if self.spec_path.is_file() else {})

    def recover_seats(self, raw, snapshot_id):
        """Apply an observation-bound, sourced supplement without rewriting raw."""
        key = f"{raw.get('source')}:{raw.get('listing_id')}:{snapshot_id}"
        supplement = self.specs.get(key)
        if supplement is None:
            return raw, []
        if supplement["raw_fingerprint"] != fingerprint(raw):
            raise ValueError("Seat supplement no longer matches the frozen raw observation")
        if normalize_item(raw)["seats"] is not None:
            return raw, []
        count = supplement["seats"]
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError("Invalid supplemented seat count")
        if not supplement.get("source_url") or not supplement.get("method"):
            raise ValueError("Seat supplement requires traceable source evidence")
        self.track(self.spec_path)
        for evidence in supplement.get("local_evidence", []):
            path = self.root / evidence["path"]
            if sha256_file(path) != evidence["sha256"]:
                raise ValueError("Supplement source evidence hash mismatch")
            self.track(path)
        return {**raw, "seats": count}, ["seats_from_" + supplement["method"]]

    def track(self, path):
        path = Path(path).resolve()
        relative = path.relative_to(self.root).as_posix()
        if relative not in self.inputs:
            self.inputs[relative] = {"path": relative, "archived_path": "inputs/" + relative,
                                     "sha256": sha256_file(path), "bytes": path.stat().st_size}
        return relative

    def recover_seller(self, raw, snapshot_id):
        """Use only the same archived observation, with hashes in the manifest."""
        if raw.get("source") != "bonbanh" or raw.get("seller_type"):
            return None, []
        digest = hashlib.sha256(str(raw.get("url", "")).encode("utf-8")).hexdigest()
        folder = self.root / "raw" / "responses" / "bonbanh" / snapshot_id
        body, meta = folder / (digest + ".html"), folder / (digest + ".meta.json")
        if not body.is_file() or not meta.is_file():
            return None, []
        body_relative = self.track(body)
        self.track(meta)
        try:
            metadata = json.loads(meta.read_text(encoding="utf-8"))
            if (metadata.get("status") != 200 or
                    normalize_url(metadata.get("url")) != normalize_url(raw.get("url")) or
                    observed_time(metadata.get("fetched_at")) != observed_time(raw.get("crawl_time"))):
                return body_relative, ["archived_response_mismatch"]
            response = Response(metadata["url"], 200, {}, body.read_bytes(), metadata.get("encoding") or "utf-8",
                                fetched_at=metadata["fetched_at"])
            parsed = BonBanhParser().detail(html(response), response)
            if str(parsed["listing_id"]) != str(raw.get("listing_id")):
                return body_relative, ["archived_response_mismatch"]
            if parsed.get("seller_type"):
                raw["seller_type"] = parsed["seller_type"]
            return body_relative, []
        except (ValueError, TypeError, KeyError, AttributeError, LookupError, ParseError):
            return body_relative, ["archived_response_unreadable"]

    def records(self, run_ids=None):
        for run_id in run_ids or ():
            if not SAFE_ID.fullmatch(run_id):
                raise ValueError("Invalid run ID")
        paths = sorted((self.root / "raw").glob("*.csv"))
        if run_ids:
            paths = [p for p in paths if any(p.stem.endswith("_" + run_id) for run_id in run_ids)]
            for run_id in run_ids:
                if not any(p.stem.endswith("_" + run_id) for p in paths):
                    raise ValueError(f"No raw CSV for snapshot {run_id}")
        if not paths:
            raise ValueError("No crawler raw snapshots found")
        for path in paths:
            relative = self.track(path)
            with path.open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                if not reader.fieldnames or "raw_json" not in reader.fieldnames:
                    raise ValueError(f"{relative}: expected a crawler raw CSV with raw_json")
                for index, row in enumerate(reader, start=2):
                    raw, reasons, details = {}, [], []
                    try:
                        raw = json.loads(row["raw_json"])
                        if not isinstance(raw, dict):
                            raise ValueError("raw_json must be an object")
                    except (ValueError, TypeError) as exc:
                        raw = {key: row.get(key) or None for key in SCHEMA}
                        reasons.append("invalid_raw_json")
                        details.append(str(exc))
                    source = str(raw.get("source") or row.get("source") or "")
                    prefix = source + "_"
                    snapshot_id = path.stem[len(prefix):] if source and path.stem.startswith(prefix) else ""
                    if not snapshot_id or not SAFE_ID.fullmatch(snapshot_id):
                        raise ValueError(f"{relative}: cannot identify snapshot from source and filename")
                    raw["source"] = source
                    response_file, flags = self.recover_seller(raw, snapshot_id) if not reasons else (None, [])
                    if not reasons:
                        raw, supplement_flags = self.recover_seats(raw, snapshot_id)
                        flags.extend(supplement_flags)
                    yield raw, {"snapshot_id": snapshot_id, "source_file": relative, "source_row": index,
                                "response_file": response_file, "quality_flags": flags}, reasons, details


def normalized_record(raw, provenance, reasons, details):
    try:
        observed = observed_time(raw.get("crawl_time"))
    except (ValueError, TypeError, OverflowError):
        observed = None
        reasons.append("invalid_crawl_time")
    try:
        item = normalize_item(raw)
        # normalize_item defaults to now for live crawling. Historical datasets never do.
        item["crawl_time"] = raw.get("crawl_time") or None
        errors = validate_item(item, raw, reference_year=observed.year if observed else 1886)
        if errors:
            reasons.append("invalid_record")
            details.extend(errors)
    except (ValueError, TypeError, OverflowError):
        item = {key: None for key in SCHEMA}
        for key in ("source", "listing_id", "url", "crawl_time"):
            item[key] = str(raw[key]) if raw.get(key) is not None else None
        reasons.append("normalization_error")
    item.update(provenance)
    item["observation_id"] = fingerprint([item["snapshot_id"], item.get("source"), str(item.get("listing_id")),
                                           item["source_file"], item["source_row"]])
    item["group_id"] = fingerprint([item.get("source"), str(item.get("listing_id"))]) if item.get("listing_id") else None
    if item.get("condition") != "used":
        reasons.append("not_used" if item.get("condition") == "new" else "condition_unknown")
    if item.get("seats") is None:
        reasons.append("seats_unknown")
    elif not isinstance(item["seats"], int) or not 4 <= item["seats"] <= 9:
        reasons.append("seats_out_of_scope")
    if observed and isinstance(item.get("year"), int):
        if item["year"] > observed.year:
            reasons.append("year_after_observation")
        else:
            item.update(observation_features(item))
            if (item["car_age"] >= POLICY["low_mileage_min_age"] and item.get("mileage") is not None
                    and item["mileage"] < POLICY["low_mileage_below_km"]):
                item["quality_flags"].append("older_vehicle_low_mileage")
    item["reasons"] = list(dict.fromkeys(reasons))
    item["validation_errors"] = details
    return item, observed


def verify_dataset(folder):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("ml_schema_version") != ML_SCHEMA_VERSION:
        raise ValueError("Unsupported ML dataset schema version")
    recipe_keys = ("ml_schema_version", "crawler_schema_version", "pipeline_version",
                   "implementation_sha256", "policy", "inputs")
    digest = fingerprint({key: manifest[key] for key in recipe_keys})
    if manifest.get("fingerprint") != digest or manifest.get("dataset_id") != "used-cars-v1-" + digest[:16]:
        raise ValueError("Dataset manifest fingerprint mismatch")
    for name in ("observations.csv", "excluded.csv"):
        expected = manifest.get("artifacts", {}).get(name)
        if not expected or sha256_file(folder / name) != expected:
            raise ValueError(f"Dataset artifact hash mismatch: {name}")
    for source in manifest["inputs"]:
        if source.get("archived_path"):
            archive = (folder / source["archived_path"]).resolve()
            archive.relative_to(folder.resolve())
            if sha256_file(archive) != source["sha256"]:
                raise ValueError(f"Archived input hash mismatch: {source['path']}")
    return manifest


def prepare_data(data_dir=Path("data"), run_ids=None):
    reader = RawReader(data_dir)
    observations, first_seen = [], {}
    for raw, provenance, reasons, details in reader.records(run_ids):
        item, observed = normalized_record(raw, provenance, reasons, details)
        observations.append((item, observed))
        if observed and item["group_id"]:
            key = item["group_id"]
            first_seen[key] = min(first_seen.get(key, observed), observed)
    # Pick the latest eligible observation without treating similar cars as duplicates.
    selected = {}
    for item, observed in sorted(observations, key=lambda pair: (
            pair[1] or datetime.min.replace(tzinfo=LOCAL_TIMEZONE), pair[0]["observation_id"]), reverse=True):
        if item["group_id"] in first_seen:
            item["first_seen_at"] = first_seen[item["group_id"]].isoformat()
        if not item["reasons"]:
            if item["group_id"] in selected:
                item["reasons"].append("duplicate_listing")
            else:
                selected[item["group_id"]] = item
    accepted = sorted(selected.values(), key=lambda item: (item["source"], item["listing_id"]))
    excluded = sorted((item for item, _ in observations if item["reasons"]), key=lambda item: item["observation_id"])
    sources = sorted(reader.inputs.values(), key=lambda item: item["path"])
    # Refuse to publish a dataset assembled while a crawler rewrote its raw exports.
    for source in sources:
        if sha256_file(reader.root / source["path"]) != source["sha256"]:
            raise ValueError(f"Input changed during preparation: {source['path']}; retry after crawling finishes")
    recipe = {"ml_schema_version": ML_SCHEMA_VERSION, "crawler_schema_version": SCHEMA_VERSION,
              "pipeline_version": PIPELINE_VERSION, "implementation_sha256": implementation_hash(),
              "policy": POLICY, "inputs": sources}
    digest = fingerprint(recipe)
    dataset_id = "used-cars-v1-" + digest[:16]
    output_root = reader.root / "ml"
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / dataset_id
    if destination.exists():
        manifest = verify_dataset(destination)
        if manifest.get("fingerprint") != digest:
            raise ValueError("Dataset ID collision")
        return destination
    with tempfile.TemporaryDirectory(prefix=".building-", dir=output_root) as temporary:
        staging = Path(temporary)
        # Crawler exports can grow on resume. Freeze exactly the inputs used by this version.
        for source in sources:
            archive = staging / source["archived_path"]
            archive.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(reader.root / source["path"], archive)
            if sha256_file(archive) != source["sha256"]:
                raise ValueError(f"Input changed while archiving: {source['path']}; retry after crawling finishes")
        atomic_csv(staging / "observations.csv", ML_FIELDS, accepted)
        atomic_csv(staging / "excluded.csv", EXCLUDED_FIELDS, excluded)
        manifest = {**recipe, "dataset_id": dataset_id, "fingerprint": digest, "git_commit": git_commit(),
                    "input_observations": len(observations), "accepted": len(accepted), "excluded": len(excluded),
                    "snapshot_ids": sorted({item["snapshot_id"] for item, _ in observations}),
                    "artifacts": {name: sha256_file(staging / name) for name in ("observations.csv", "excluded.csv")}}
        write_json(staging / "manifest.json", manifest)
        from car_price_ml.quality import write_quality
        write_quality(staging)
        staging.rename(destination)
    return destination
