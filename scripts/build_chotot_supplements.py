"""Freeze missing-seat supplements from matching saved listings and reviewed URLs."""

import csv
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup

from car_crawler.pipelines.normalizer import normalize_item
from car_crawler.utils.text import fold
from car_price_ml.data import fingerprint, sha256_file, write_json


def build(data_dir=Path("data")):
    data_dir = Path(data_dir)
    references = json.loads(Path("examples/chotot_seat_references_20261123.json").read_text(encoding="utf-8"))
    reviewed = {row["listing_id"]: row for row in references["references"]}
    evidence = json.loads((data_dir / "imports/chotot_archived_evidence_inventory.json").read_text(encoding="utf-8"))
    evidence = {row["listing_id"]: row for row in evidence}
    latest = {}
    for path in sorted((data_dir / "raw").glob("chotot_*.csv")):
        snapshot = path.stem[len("chotot_"):]
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                raw = json.loads(row["raw_json"])
                key = str(raw["listing_id"])
                if key not in latest or raw["crawl_time"] > latest[key][0]["crawl_time"]:
                    latest[key] = raw, snapshot
    entries, unresolved = {}, []
    for identifier, (raw, snapshot) in latest.items():
        item = normalize_item(raw)
        if item["condition"] != "used" or item["seats"] is not None:
            continue
        listing = evidence.get(identifier)
        values = []
        if listing:
            body = Path(listing["archived_response"])
            if sha256_file(body) != listing["response_sha256"]:
                raise ValueError("Listing evidence changed")
            soup = BeautifulSoup(body.read_bytes(), "html.parser")
            node = soup.find("script", id="__NEXT_DATA__")
            ad = json.loads(node.get_text())["props"]["initialState"]["adView"]["adInfo"]["ad"]
            text = fold(str(ad.get("subject", "")) + " " + str(ad.get("body", "")))
            values = sorted({int(match[1]) for match in re.finditer(r"(?<![\d+])(\d{1,2})\s*cho(?:\s+ngoi)?\b", text)})
        source = reviewed.get(identifier)
        if len(values) == 1:
            count, method, url, note = values[0], "listing_description", item["url"], "Unique explicit seat count in matching archived listing title/description."
        elif source and len(values) == 0:
            count, method, url, note = source["seats"], "manufacturer_reference", source["source_url"], source["source_note"]
        else:
            unresolved.append({"listing_id": identifier, "brand": item["brand"], "model": item["model"],
                               "year": item["year"], "reason": "ambiguous_or_no_exact_supported_configuration"})
            continue
        local = []
        if listing:
            for field in ("archived_response", "archived_metadata"):
                path = Path(listing[field])
                local.append({"path": path.relative_to(data_dir).as_posix(), "sha256": sha256_file(path)})
        entries[f"chotot:{identifier}:{snapshot}"] = {
            "raw_fingerprint": fingerprint(raw), "brand": item["brand"], "model": item["model"],
            "year": item["year"], "seats": count, "method": method, "source_url": url,
            "source_note": note, "reviewed_on": references["retrieved_on"], "local_evidence": local,
            "not_vin_or_registration_verified": method == "manufacturer_reference",
        }
    folder = data_dir / "enrichments"
    folder.mkdir(parents=True, exist_ok=True)
    result = {"schema_version": 1, "reviewed_on": references["retrieved_on"], "entries": entries,
              "unresolved": unresolved, "raw_files_modified": False}
    destination = folder / "vehicle_specs_chotot_20261123.json"
    if destination.exists():
        if json.loads(destination.read_text(encoding="utf-8")) != result:
            raise ValueError("Existing seat supplement differs; create a new reviewed version")
    else:
        write_json(destination, result)
    print(json.dumps({"supplemented": len(entries), "unresolved": len(unresolved),
                      "description": sum(row["method"] == "listing_description" for row in entries.values()),
                      "manufacturer_reference": sum(row["method"] == "manufacturer_reference" for row in entries.values())}, indent=2))


if __name__ == "__main__":
    build()
