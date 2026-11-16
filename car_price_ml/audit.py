"""Trace low-mileage flags back to frozen raw data and matching saved HTML."""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import uuid

from car_crawler.core.response import Response
from car_crawler.parsers.bonbanh_parser import BonBanhParser
from car_crawler.parsers.common import ParseError, html
from car_crawler.pipelines.csv_writer import atomic_csv
from car_crawler.pipelines.normalizer import normalize_item
from car_crawler.utils.url import normalize_url
from car_price_ml.data import SAFE_ID, fingerprint, implementation_hash, observed_time, sha256_file, verify_dataset, write_json
from car_price_ml.quality import read_rows


AUDIT_FIELDS = ("observation_id", "group_id", "listing_id", "snapshot_id", "url", "year", "car_age",
                "dataset_mileage_km", "raw_mileage_text", "raw_mileage_km", "raw_status", "html_mileage_text",
                "html_mileage_km", "html_status", "raw_file", "raw_row", "html_file", "metadata_file", "needs_review")


def audit_data(dataset_id, data_dir=Path("data")):
    if not isinstance(dataset_id, str) or not SAFE_ID.fullmatch(dataset_id):
        raise ValueError("Invalid dataset ID")
    data_dir = Path(data_dir).resolve()
    dataset = data_dir / "ml" / dataset_id
    manifest = verify_dataset(dataset)
    inputs = {item["path"]: item for item in manifest["inputs"]}
    rows = read_rows(dataset / "observations.csv")
    flagged = [row for row in rows if "older_vehicle_low_mileage" in json.loads(row["quality_flags"])]
    audit_id = "audit_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    root = data_dir / "audits"
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".building-", dir=root) as temporary:
        staging = Path(temporary)
        evidence, cached_csv, results = {}, {}, []

        def freeze(relative):
            path = Path(relative)
            if path.is_absolute() or path.drive or ".." in path.parts:
                raise ValueError("Unsafe audit input path")
            if relative in evidence:
                return staging / evidence[relative]["archived_path"]
            original = dataset / inputs[relative]["archived_path"] if relative in inputs else data_dir / path
            if not original.is_file():
                return None
            content = original.read_bytes()
            digest = hashlib.sha256(content).hexdigest()
            if relative in inputs and digest != inputs[relative]["sha256"]:
                raise ValueError("Audit input differs from its frozen dataset source")
            destination = staging / "inputs" / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
            evidence[relative] = {"path": relative, "archived_path": destination.relative_to(staging).as_posix(),
                                  "sha256": digest, "bytes": len(content),
                                  "origin": "dataset_archive" if relative in inputs else "saved_crawler_response"}
            return destination

        for row in flagged:
            result = {key: row[key] for key in ("observation_id", "group_id", "listing_id", "snapshot_id", "url", "year", "car_age")}
            result.update(dataset_mileage_km=int(row["mileage"]), raw_mileage_text=None, raw_mileage_km=None,
                          raw_status="missing", html_mileage_text=None, html_mileage_km=None, html_status="missing",
                          raw_file=row["source_file"], raw_row=int(row["source_row"]), html_file=None, metadata_file=None,
                          needs_review=True)
            relative = row["source_file"]
            if relative not in inputs:
                raise ValueError("Audit raw CSV is not in the dataset input manifest")
            raw_path = freeze(relative)
            if relative not in cached_csv:
                cached_csv[relative] = read_rows(raw_path)
            offset = int(row["source_row"]) - 2
            if not 0 <= offset < len(cached_csv[relative]):
                raise ValueError("Audit raw row is outside its source CSV")
            raw = json.loads(cached_csv[relative][offset]["raw_json"])
            if (str(raw.get("listing_id")) != row["listing_id"] or raw.get("source") != row["source"]
                    or normalize_url(raw.get("url")) != normalize_url(row["url"])
                    or observed_time(raw.get("crawl_time")) != observed_time(row["crawl_time"])):
                raise ValueError("Audit raw identity/time does not match dataset observation")
            result["raw_mileage_text"] = raw.get("mileage_raw", raw.get("mileage"))
            result["raw_mileage_km"] = normalize_item(raw)["mileage"]
            result["raw_status"] = "matches" if result["raw_mileage_km"] == result["dataset_mileage_km"] else "mismatch"
            if row["source"] == "bonbanh":
                if not SAFE_ID.fullmatch(row["snapshot_id"]):
                    raise ValueError("Invalid audit snapshot ID")
                digest = hashlib.sha256(row["url"].encode("utf-8")).hexdigest()
                base = f"raw/responses/bonbanh/{row['snapshot_id']}/{digest}"
                body_path, meta_path = freeze(base + ".html"), freeze(base + ".meta.json")
                if body_path is not None and meta_path is not None:
                    result.update(html_file=body_path.relative_to(staging).as_posix(),
                                  metadata_file=meta_path.relative_to(staging).as_posix())
                    try:
                        metadata = json.loads(meta_path.read_text(encoding="utf-8"))
                        if (metadata.get("status") != 200 or
                                normalize_url(metadata.get("url")) != normalize_url(row["url"]) or
                                observed_time(metadata.get("fetched_at")) != observed_time(row["crawl_time"])):
                            result["html_status"] = "metadata_mismatch"
                        else:
                            response = Response(metadata["url"], 200, {}, body_path.read_bytes(),
                                                metadata.get("encoding") or "utf-8", fetched_at=metadata["fetched_at"])
                            parsed = BonBanhParser().detail(html(response), response)
                            if str(parsed["listing_id"]) != row["listing_id"]:
                                result["html_status"] = "metadata_mismatch"
                            else:
                                result["html_mileage_text"] = parsed.get("mileage_raw")
                                result["html_mileage_km"] = normalize_item(parsed)["mileage"]
                                result["html_status"] = "matches" if result["html_mileage_km"] == result["dataset_mileage_km"] else "mismatch"
                    except (ValueError, TypeError, KeyError, AttributeError, LookupError, ParseError):
                        result["html_status"] = "parse_error"
            results.append(result)
        results.sort(key=lambda row: row["observation_id"])
        atomic_csv(staging / "low_mileage.csv", AUDIT_FIELDS, results)
        summary = {"flagged_samples": len(results), "zero_mileage_samples": sum(row["dataset_mileage_km"] == 0 for row in results),
                   "raw_status": dict(sorted(Counter(row["raw_status"] for row in results).items())),
                   "html_status": dict(sorted(Counter(row["html_status"] for row in results).items())),
                   "automatically_corrected_samples": 0, "needs_manual_review": len(results)}
        write_json(staging / "summary.json", summary)
        (staging / "report.md").write_text(audit_report(dataset_id, summary, results), encoding="utf-8")
        metadata = {"schema_version": 1, "kind": "low_mileage_source_audit", "audit_id": audit_id,
                    "created_at": datetime.now(timezone.utc).isoformat(), "dataset_id": dataset_id,
                    "dataset_fingerprint": manifest["fingerprint"], "policy": manifest["policy"],
                    "implementation_sha256": fingerprint({"audit": sha256_file(__file__), "data_pipeline": implementation_hash()}),
                    "summary": summary, "inputs": sorted(evidence.values(), key=lambda item: item["path"]),
                    "uses_prices_or_model_errors": False,
                    "artifacts": {path.relative_to(staging).as_posix(): sha256_file(path)
                                  for path in sorted(staging.rglob("*")) if path.is_file()}}
        write_json(staging / "manifest.json", metadata)
        staging.rename(root / audit_id)
    return metadata


def audit_report(dataset_id, summary, rows):
    lines = ["# Đối chiếu cờ kilomet thấp với nguồn đã lưu", "", f"Dataset: `{dataset_id}`", "",
             f"Mẫu gắn cờ: {summary['flagged_samples']}; kilomet bằng 0: {summary['zero_mileage_samples']}.",
             f"Raw: {summary['raw_status']}; HTML: {summary['html_status']}.", "",
             "| Tin | Năm | Tuổi | Km dataset | Chuỗi raw | Chuỗi HTML | Raw | HTML |",
             "| --- | ---: | ---: | ---: | --- | --- | --- | --- |"]
    for row in rows:
        values = [row[key] for key in ("listing_id", "year", "car_age", "dataset_mileage_km", "raw_mileage_text",
                                      "html_mileage_text", "raw_status", "html_status")]
        lines.append("| " + " | ".join(str(value if value is not None else "").replace("|", "\\|").replace("\n", " ") for value in values) + " |")
    lines.extend(["", "Giá trị khớp raw/HTML xác nhận cách trích xuất nhất quán với nguồn, chưa xác nhận quãng đường thực tế của xe.",
                  "Tất cả mẫu vẫn cần rà soát; không tự sửa số 0, nhân kilomet với 1.000, loại mẫu hoặc thay dataset/model.",
                  "Chỉ tin HTML có URL/ID/thời điểm metadata khớp quan sát; chứng cứ được sao chép và ghi hash.",
                  "Không dùng giá hoặc sai số mô hình trong đối chiếu này. File low_mileage.csv có định danh và đường dẫn để truy vết."])
    return "\n".join(lines) + "\n"


def verify_audit(audit_id, data_dir=Path("data")):
    if not isinstance(audit_id, str) or not SAFE_ID.fullmatch(audit_id):
        raise ValueError("Invalid audit ID")
    folder = Path(data_dir).resolve() / "audits" / audit_id
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or manifest.get("kind") != "low_mileage_source_audit" or manifest.get("audit_id") != audit_id:
        raise ValueError("Unsupported or mismatched audit manifest")
    for name, expected in manifest["artifacts"].items():
        path = Path(name)
        if path.is_absolute() or path.drive or ".." in path.parts or sha256_file(folder / path) != expected:
            raise ValueError("Audit artifact hash mismatch")
    return manifest
