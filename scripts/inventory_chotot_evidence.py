"""Recreate Chotot evidence inventories from copied raw CSV and saved HTML."""

import csv
import hashlib
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup

from car_crawler.pipelines.normalizer import normalize_item
from car_crawler.utils.text import fold
from car_crawler.utils.url import normalize_url
from car_price_ml.data import sha256_file, write_json


def inventory(data_dir=Path("data")):
    data_dir = Path(data_dir)
    latest = {}
    for path in sorted((data_dir / "raw").glob("chotot_*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                raw = json.loads(row["raw_json"])
                identifier = str(raw["listing_id"])
                if identifier not in latest or raw["crawl_time"] > latest[identifier][0]["crawl_time"]:
                    latest[identifier] = (raw, path.stem[len("chotot_"):], path)
    missing, archived = [], []
    for identifier, (raw, snapshot, path) in latest.items():
        item = normalize_item(raw)
        if item["condition"] != "used":
            continue
        if item["seats"] is None:
            missing.append({**{key: item.get(key) for key in
                ("listing_id", "brand", "model", "year", "title", "body_type", "fuel", "url")},
                "seat_attribute": raw.get("attributes_raw", {}).get("carseats")})
        digest = hashlib.sha256(normalize_url(item["url"]).encode("utf-8")).hexdigest()
        folder = data_dir / "raw/responses/chotot" / snapshot
        body, meta = folder / (digest + ".html"), folder / (digest + ".meta.json")
        metadata = json.loads(meta.read_text(encoding="utf-8"))
        if (normalize_url(metadata["url"]) != normalize_url(item["url"])
                or metadata["fetched_at"] != raw["crawl_time"] or metadata["status"] != 200):
            raise ValueError("Archived metadata does not match the observation")
        soup = BeautifulSoup(body.read_bytes(), "html.parser")
        node = soup.find("script", id="__NEXT_DATA__")
        ad = json.loads(node.get_text())["props"]["initialState"]["adView"]["adInfo"]["ad"]
        if str(ad["list_id"]) != identifier:
            raise ValueError("Archived ad ID differs from raw")
        text = fold(str(ad.get("subject", "")) + " " + str(ad.get("body", "")))
        seat_values = sorted({int(m[1]) for m in re.finditer(r"(?<![\d+])(\d{1,2})\s*cho(?:\s+ngoi)?\b", text)})
        archived.append({**{key: item.get(key) for key in
            ("listing_id", "brand", "model", "year", "title", "seats", "url", "crawl_time")},
            "snapshot_id": snapshot, "raw_source": path.as_posix(),
            "archived_response": body.as_posix(), "archived_metadata": meta.as_posix(),
            "response_sha256": sha256_file(body), "source_ad_seats_code": ad.get("carseats"),
            "description_seat_values": seat_values,
            "account_key": hashlib.sha256(str(ad["account_id"]).encode("utf-8")).hexdigest() if ad.get("account_id") else None,
            "photo_urls": ad.get("images", [])})
    folder = data_dir / "imports"
    folder.mkdir(parents=True, exist_ok=True)
    for name, content in (("chotot_missing_seats_inventory.json", missing),
                          ("chotot_archived_evidence_inventory.json", archived)):
        target = folder / name
        if target.exists():
            if json.loads(target.read_text(encoding="utf-8")) != content:
                raise ValueError(f"Existing inventory differs; create a versioned inventory: {target}")
        else:
            write_json(target, content)
    return {"used_listings": len(archived), "missing_seats_before_supplements": len(missing),
            "id_url_timestamp_checks": "passed", "existing_inventories_unchanged": True}


if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2))
