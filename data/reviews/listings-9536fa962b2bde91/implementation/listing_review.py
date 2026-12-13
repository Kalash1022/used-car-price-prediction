"""Conservative seller evidence and cross-listing candidates from saved HTML.

No requests, target values, automatic corrections or vehicle-group merges.
Shared URLs are evidence of reused photos, not proof of the same vehicle.
"""

from collections import Counter, defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from car_crawler.core.response import Response
from car_crawler.parsers.bonbanh_parser import BonBanhParser, seller_type
from car_crawler.parsers.common import ParseError, html
from car_crawler.utils.text import fold
from car_crawler.utils.url import normalize_url
from car_price_ml.data import SAFE_ID, observed_time, verify_dataset
from car_price_ml.provenance import json_bytes, load_review, publish_review, safe_relative
from car_price_ml.quality import read_rows
from car_price_ml.usage import TEST_ROLES, load_usage


KIND = "listing_source_review"
CORE = ("brand", "model", "year")
SPECS = (*CORE, "trim", "fuel", "transmission", "body_type", "seats", "engine_capacity_l", "location")
POLICY = {"version": 1, "shared_photo_max_groups": 10,
          "shared_photo": "same normalized car-photo URL and nonmissing equal brand/model/year",
          "specs": "same uploader account, all specified fields nonmissing/equal, equal strictly positive mileage",
          "zero_or_missing_mileage_matches_specs": False, "automatic_merges": False,
          "photo_bytes_downloaded_or_compared": False, "uses_prices_or_model_errors": False}


def photo_evidence(soup, row):
    photos, accounts = set(), set()
    targets = [node.get("href") for node in soup.select("a.highslide[href]")]
    targets += [node.get("src") for node in soup.select("a.highslide img[src]")]
    targets += [row.get("image")]
    for value in targets:
        url = normalize_url(value, row["url"])
        if not url:
            continue
        parts = urlsplit(url)
        if not parts.hostname or not (parts.hostname == "bonbanh.com" or parts.hostname.endswith(".bonbanh.com")):
            continue
        match = re.fullmatch(r"/uploads/users/(\d+)/car/(\d+)/[^/]+\.(?:jpg|jpeg|png|webp)", parts.path, re.I)
        if not match:
            continue
        # Keep the complete URL: filenames alone are not unique and logos are ignored.
        photos.add(url)
        if match[2] == row["listing_id"]:
            accounts.add(match[1])
    account = hashlib.sha256(("bonbanh-uploader:" + next(iter(accounts))).encode()).hexdigest() if len(accounts) == 1 else None
    return sorted(photos), account


def duplicate_candidates(rows, evidence, roles):
    index = {row["group_id"]: row for row in rows}
    by_photo, by_specs = defaultdict(set), defaultdict(set)
    for row in rows:
        item = evidence[row["group_id"]]
        if item["source_status"] != "matches":
            continue
        core = tuple(fold(str(row.get(field) or "")) for field in CORE)
        if not all(core):
            continue
        for photo in item["photo_urls"]:
            by_photo[photo].add(row["group_id"])
        values = tuple(fold(str(row.get(field) or "")) for field in SPECS)
        # Do not use absent/zero mileage as an identity signal.
        if all(values) and item["uploader_key"] and row.get("mileage") and float(row["mileage"]) > 0:
            by_specs[(item["uploader_key"], *values, float(row["mileage"]))].add(row["group_id"])
    matches = defaultdict(lambda: {"reasons": set(), "shared_photo_urls": set()})
    ignored = 0
    for url, group_ids in sorted(by_photo.items()):
        if len(group_ids) > POLICY["shared_photo_max_groups"]:
            ignored += 1
            continue
        for left, right in combinations(sorted(group_ids), 2):
            if all(fold(str(index[left][field])) == fold(str(index[right][field])) for field in CORE):
                matches[left, right]["reasons"].add("shared_car_photo_url_and_core_specs")
                matches[left, right]["shared_photo_urls"].add(url)
    for group_ids in by_specs.values():
        for pair in combinations(sorted(group_ids), 2):
            matches[pair]["reasons"].add("same_uploader_specs_and_positive_mileage")
    results = []
    for (left, right), match in sorted(matches.items()):
        left_roles, right_roles = set(roles.get(left, ())), set(roles.get(right, ()))
        cross = bool((TEST_ROLES & left_roles and {"train", "validation", "development"} & right_roles)
                     or (TEST_ROLES & right_roles and {"train", "validation", "development"} & left_roles))
        results.append({"left_group_id": left, "right_group_id": right,
                        "left_listing_id": index[left]["listing_id"], "right_listing_id": index[right]["listing_id"],
                        "left_url": index[left]["url"], "right_url": index[right]["url"],
                        "left_roles": sorted(left_roles), "right_roles": sorted(right_roles),
                        "reasons": sorted(match["reasons"]), "shared_photo_urls": sorted(match["shared_photo_urls"]),
                        "crosses_development_test": cross, "status": "needs_review", "automatically_merged": False})
    return results, ignored


def review_listings(dataset_id, usage_id, data_dir=Path("data")):
    if not isinstance(dataset_id, str) or not SAFE_ID.fullmatch(dataset_id):
        raise ValueError("Invalid dataset ID")
    data_dir = Path(data_dir).resolve()
    dataset = data_dir / "ml" / dataset_id
    manifest = verify_dataset(dataset)
    usage, entries = load_usage(usage_id, data_dir)
    roles = {entry["group_id"]: {item["role"] for item in entry["memberships"]} for entry in entries}
    rows = read_rows(dataset / "observations.csv")
    inputs = {item["path"]: item for item in manifest["inputs"]}
    files = {"dataset_manifest.json": (dataset / "manifest.json").read_bytes(),
             "observations.csv": (dataset / "observations.csv").read_bytes(),
             "usage_manifest.json": (data_dir / "reviews" / usage_id / "manifest.json").read_bytes(),
             "usage_groups.json": (data_dir / "reviews" / usage_id / "groups.json").read_bytes(),
             "implementation/listing_review.py": Path(__file__).read_bytes()}

    def freeze(relative):
        relative = safe_relative(relative).as_posix()
        name = "inputs/" + relative
        if name in files:
            return files[name], name
        original = dataset / inputs[relative]["archived_path"] if relative in inputs else data_dir / relative
        if not original.is_file():
            return None, None
        content = original.read_bytes()
        if relative in inputs and hashlib.sha256(content).hexdigest() != inputs[relative]["sha256"]:
            raise ValueError("Listing evidence differs from dataset archive")
        files[name] = content
        return content, name

    results = []
    for row in sorted(rows, key=lambda item: item["group_id"]):
        result = {key: row[key] for key in ("observation_id", "group_id", "source", "listing_id", "snapshot_id", "url")}
        result.update(dataset_seller_type=row["seller_type"] or None, html_seller_type=None,
                      source_status="missing", seller_status="unverified_source", html_file=None, metadata_file=None,
                      photo_urls=[], uploader_key=None)
        if row["source"] != "bonbanh":
            result["source_status"] = "unsupported_source"
        else:
            digest = hashlib.sha256(row["url"].encode()).hexdigest()
            stem = f"raw/responses/bonbanh/{row['snapshot_id']}/{digest}"
            body, result["html_file"] = freeze(stem + ".html")
            meta, result["metadata_file"] = freeze(stem + ".meta.json")
            if body is not None and meta is not None:
                try:
                    metadata = json.loads(meta)
                    if (metadata.get("status") != 200 or normalize_url(metadata.get("url")) != normalize_url(row["url"])
                            or observed_time(metadata.get("fetched_at")) != observed_time(row["crawl_time"])):
                        result["source_status"] = "metadata_mismatch"
                    else:
                        response = Response(metadata["url"], 200, {}, body, metadata.get("encoding") or "utf-8",
                                            fetched_at=metadata["fetched_at"])
                        soup = html(response)
                        parsed = BonBanhParser().detail(soup, response)
                        if str(parsed["listing_id"]) != row["listing_id"]:
                            result["source_status"] = "metadata_mismatch"
                        else:
                            result["source_status"] = "matches"
                            actual = seller_type(soup, row["url"])
                            expected = row["seller_type"] or None
                            result["html_seller_type"] = actual
                            result["seller_status"] = ("confirmed" if actual else "unknown_no_evidence") if actual == expected else "mismatch"
                            result["photo_urls"], result["uploader_key"] = photo_evidence(soup, row)
                except (ValueError, TypeError, KeyError, AttributeError, LookupError, ParseError):
                    result["source_status"] = "parse_error"
        results.append(result)
    candidates, ignored = duplicate_candidates(rows, {item["group_id"]: item for item in results}, roles)
    summary = {"samples": len(rows), "source_status": dict(sorted(Counter(item["source_status"] for item in results).items())),
               "seller_status": dict(sorted(Counter(item["seller_status"] for item in results).items())),
               "samples_with_uploader_key": sum(bool(item["uploader_key"]) for item in results),
               "samples_with_car_photos": sum(bool(item["photo_urls"]) for item in results),
               "duplicate_candidate_pairs": len(candidates),
               "candidate_groups": len({item[key] for item in candidates for key in ("left_group_id", "right_group_id")}),
               "candidate_pairs_crossing_development_test": sum(item["crosses_development_test"] for item in candidates),
               "ignored_nonspecific_photo_urls": ignored, "automatically_merged_groups": 0,
               "mileage_flags_still_requiring_actual_verification": sum("older_vehicle_low_mileage" in json.loads(row["quality_flags"]) for row in rows)}
    files.update({"source_evidence.json": json_bytes(results), "duplicate_candidates.json": json_bytes(candidates),
                  "summary.json": json_bytes(summary)})
    lines = ["# Rà soát người bán và ứng viên xe đăng lại", "", f"Dataset: `{dataset_id}`; ledger: `{usage_id}`.", "",
             "```json", json.dumps(summary, ensure_ascii=False, indent=2), "```", "",
             "| Tin trái | Tin phải | Bằng chứng | Qua development/Test |", "| --- | --- | --- | --- |"]
    for item in candidates:
        lines.append(f"| {item['left_listing_id']} | {item['right_listing_id']} | {', '.join(item['reasons'])} | {item['crosses_development_test']} |")
    lines.extend(["", "Mỗi cặp chỉ là ứng viên cần rà soát; chưa xác nhận là cùng xe và chưa gộp nhóm.",
                  "URL ảnh giống nhau chỉ chứng minh có dùng lại đường dẫn; chưa tải/so sánh nội dung ảnh. Không tìm được cặp cũng không chứng minh không trùng xe.",
                  "Uploader key băm từ tài khoản trong đường dẫn ảnh; không suy ra người bán là cá nhân hay salon từ key hoặc việc thiếu link salon.",
                  "Chỉ đối chiếu HTML có URL/ID/thời điểm khớp; giữ thiếu seller_type khi không có bằng chứng.",
                  "Không dùng giá hoặc sai số để tìm cặp. Kilomet thực tế vẫn chưa được xác minh; giữ nguyên số 0 và số nhỏ.",
                  "check-usage --review-id có thể giữ ngoài development các ứng viên nối với nhóm Test; đây là cách ly để rà soát, không phải gộp xe."])
    files["report.md"] = ("\n".join(lines) + "\n").encode("utf-8")
    return publish_review(data_dir, KIND, "listings", {"dataset_id": dataset_id, "dataset_fingerprint": manifest["fingerprint"],
                          "usage_id": usage_id, "usage_fingerprint": usage["fingerprint"], "policy": POLICY, "summary": summary}, files)


def load_listing_review(review_id, data_dir=Path("data")):
    folder, manifest = load_review(review_id, data_dir, KIND, "listings")
    candidates = json.loads((folder / "duplicate_candidates.json").read_text(encoding="utf-8"))
    if len(candidates) != manifest["summary"]["duplicate_candidate_pairs"]:
        raise ValueError("Listing review candidate counts mismatch")
    return manifest, candidates


def candidate_quarantine(candidates, protected):
    """Conservative connected closure, without changing any vehicle group ID."""
    neighbors = defaultdict(set)
    for item in candidates:
        left, right = item["left_group_id"], item["right_group_id"]
        neighbors[left].add(right)
        neighbors[right].add(left)
    visited, pending = set(protected), list(protected)
    while pending:
        for neighbor in neighbors[pending.pop()] - visited:
            visited.add(neighbor)
            pending.append(neighbor)
    return visited
