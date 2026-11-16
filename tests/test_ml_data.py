import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from car_crawler.core.response import Response
from car_crawler.parsers.bonbanh_parser import BonBanhParser
from car_crawler.parsers.common import html
from car_crawler.pipelines.csv_writer import RAW_SCHEMA, atomic_csv
from car_crawler.pipelines.normalizer import normalize_item
from car_price_ml.data import observation_features, observed_time, prepare_data, sha256_file
from car_price_ml.main import main
from car_price_ml.quality import quality_report, read_rows, write_quality


def raw_item(identifier="1", **overrides):
    result = {"source": "bonbanh", "listing_id": identifier, "url": f"https://bonbanh.com/xe-toyota-vios-2023-{identifier}",
              "title": "Xe Toyota Vios G CVT 2023", "brand": "Toyota", "model": "Vios", "year": "2023",
              "price_raw": "450 triệu", "mileage_raw": "25 Km", "fuel": "Xăng 1.5 L",
              "crawl_time": "2026-11-10T16:00:00+00:00", "attributes_raw": {
                  "tinh trang": "Xe đã dùng", "so cho ngoi": "5 chỗ", "dong co": "Xăng 1.5 L"}}
    result.update(overrides)
    return result


def raw_snapshot(root, snapshot_id, records):
    path = Path(root) / "raw" / f"bonbanh_{snapshot_id}.csv"
    atomic_csv(path, RAW_SCHEMA, ({**record, "raw_json": record} for record in records))
    return path


class VehicleSchemaTests(unittest.TestCase):
    def test_legacy_attributes_units_trim_and_unknown_condition(self):
        item = normalize_item(raw_item())
        self.assertEqual((item["condition"], item["seats"], item["engine_capacity_l"], item["trim"]),
                         ("used", 5, 1.5, "G CVT"))
        raw = raw_item(attributes_raw={"tinh trang": 1, "so cho ngoi": "Không rõ", "dong co": "1,998 cc"})
        item = normalize_item(raw)
        self.assertIsNone(item["condition"])
        self.assertIsNone(item["seats"])
        self.assertEqual(item["engine_capacity_l"], 1.998)
        self.assertIsNone(normalize_item(raw_item(title="Thông tin chưa xác định"))["trim"])

    def test_electric_capacity_is_not_applicable_and_zero_mileage_is_present(self):
        item = normalize_item(raw_item(fuel="Điện", mileage_raw="0 Km"))
        self.assertIsNone(item["engine_capacity_l"])
        features = observation_features(item)
        self.assertEqual(features["engine_capacity_status"], "not_applicable")
        self.assertEqual(features["mileage_missing"], 0)
        self.assertEqual(features["mileage_per_year"], 0)
        item["mileage"] = None
        self.assertEqual(observation_features(item)["mileage_missing"], 1)

    def test_age_uses_utc_plus_seven_and_zero_age_is_not_divided(self):
        item = normalize_item(raw_item(year="2026", crawl_time="2025-12-31T17:00:00Z"))
        self.assertEqual(observation_features(item)["car_age"], 0)
        self.assertIsNone(observation_features(item)["mileage_per_year"])
        item["crawl_time"] = "2025-12-31T16:59:59Z"
        with self.assertRaises(ValueError):
            observation_features(item)
        with self.assertRaises(ValueError):
            observed_time("2026-01-01T00:00:00")

    def test_salon_link_must_belong_to_contact_box_and_bonbanh(self):
        base = raw_item()["url"]
        prefix = '<h1>Xe Toyota Vios G CVT 2023 - 450 Triệu</h1><div class="box_car_detail"></div>'
        for link, expected in (("https://dealer-example.bonbanh.com", "dealer"),
                               ("/salon-example", "dealer"), ("https://bonbanh.com.evil.example/salon", None)):
            body = prefix + f'<div class="contact-box"><a href="{link}">Salon</a></div>'
            response = Response(base, 200, {}, body.encode())
            self.assertEqual(BonBanhParser().detail(html(response), response)["seller_type"], expected)
        response = Response(base, 200, {}, (prefix + '<a href="/salon-oto">Navigation</a>').encode())
        self.assertIsNone(BonBanhParser().detail(html(response), response)["seller_type"])


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_scope_reasons_review_flag_and_reproducible_artifacts(self):
        records = [raw_item("1"), raw_item("2", condition="Xe mới"), raw_item("3", seats="29 chỗ"),
                   raw_item("4", attributes_raw={}), raw_item("5", mileage_raw=None)]
        original = raw_snapshot(self.root, "first", records)
        before = sha256_file(original)
        folder = prepare_data(self.root)
        report = quality_report(folder)
        self.assertEqual((report["input_observations"], report["accepted"], report["excluded"]), (5, 2, 3))
        self.assertEqual(report["excluded_by_reason"], {"not_used": 1, "seats_out_of_scope": 1,
                                                     "condition_unknown": 1, "seats_unknown": 1})
        self.assertEqual(report["review_flags"]["older_vehicle_low_mileage"], 1)
        self.assertEqual(report["missingness"]["mileage"]["count"], 1)
        row = next(row for row in read_rows(folder / "observations.csv") if row["listing_id"] == "1")
        self.assertEqual(row["mileage"], "25")
        self.assertEqual(row["car_age"], "3")
        self.assertEqual(row["source_row"], "2")
        artifacts = {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        self.assertEqual(prepare_data(self.root), folder)
        write_quality(folder)
        self.assertEqual(artifacts, {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()})
        self.assertEqual(sha256_file(original), before)

    def test_latest_eligible_observation_wins_and_first_seen_is_preserved(self):
        raw_snapshot(self.root, "first", [raw_item("1"), raw_item("2")])
        raw_snapshot(self.root, "second", [raw_item("1", crawl_time="2026-11-11T16:00:00Z", price_raw="440 triệu")])
        folder = prepare_data(self.root)
        rows = read_rows(folder / "observations.csv")
        self.assertEqual(len(rows), 2)
        one = next(row for row in rows if row["listing_id"] == "1")
        self.assertEqual(one["snapshot_id"], "second")
        self.assertEqual(one["price"], "440000000")
        self.assertEqual(one["first_seen_at"], "2026-11-10T23:00:00+07:00")
        self.assertEqual(quality_report(folder)["excluded_by_reason"], {"duplicate_listing": 1})
        selected = prepare_data(self.root, ["first"])
        self.assertNotEqual(selected, folder)
        self.assertEqual(quality_report(selected)["excluded"], 0)

    def test_invalid_time_future_year_invalid_price_and_raw_json_are_accounted_for(self):
        path = raw_snapshot(self.root, "first", [raw_item("1", crawl_time=None), raw_item("2", year="2027"),
                                                   raw_item("3", price_raw="Thỏa thuận")])
        with path.open("a", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=RAW_SCHEMA)
            writer.writerow({"source": "bonbanh", "listing_id": "4", "raw_json": "not-json"})
        report = quality_report(prepare_data(self.root))
        self.assertEqual((report["input_observations"], report["accepted"], report["excluded"]), (4, 0, 4))
        for reason in ("invalid_crawl_time", "year_after_observation", "invalid_record", "invalid_raw_json"):
            self.assertIn(reason, report["excluded_by_reason"])

    def test_archived_html_recovers_seller_with_provenance_without_rewriting_raw(self):
        raw = raw_item()
        original = raw_snapshot(self.root, "first", [raw])
        original_hash = sha256_file(original)
        folder = self.root / "raw" / "responses" / "bonbanh" / "first"
        folder.mkdir(parents=True)
        digest = hashlib.sha256(raw["url"].encode()).hexdigest()
        fixture = (Path(__file__).parent / "fixtures" / "bonbanh_detail.html").read_text(encoding="utf-8")
        fixture += '<div class="contact-box"><a href="https://example-dealer.bonbanh.com">Dealer</a></div>'
        (folder / (digest + ".html")).write_text(fixture, encoding="utf-8")
        # The synthetic HTML parser derives the ID from the response URL, not the title.
        meta = {"status": 200, "url": raw["url"], "fetched_at": raw["crawl_time"], "encoding": "utf-8"}
        (folder / (digest + ".meta.json")).write_text(json.dumps(meta), encoding="utf-8")
        result = prepare_data(self.root)
        row = read_rows(result / "observations.csv")[0]
        self.assertEqual(row["seller_type"], "dealer")
        self.assertTrue(row["response_file"].endswith(".html"))
        manifest = json.loads((result / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["inputs"]), 3)
        self.assertEqual(sha256_file(original), original_hash)
        meta["fetched_at"] = "2020-01-01T00:00:00Z"
        (folder / (digest + ".meta.json")).write_text(json.dumps(meta), encoding="utf-8")
        other = prepare_data(self.root)
        row = read_rows(other / "observations.csv")[0]
        self.assertEqual(row["seller_type"], "")
        self.assertIn("archived_response_mismatch", json.loads(row["quality_flags"]))

    def test_tampered_artifact_is_rejected_and_input_change_creates_a_new_version(self):
        raw_snapshot(self.root, "first", [raw_item()])
        folder = prepare_data(self.root)
        (folder / "observations.csv").write_text("corrupted", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            quality_report(folder)
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            prepare_data(self.root)
        raw_snapshot(self.root, "first", [raw_item(price_raw="460 triệu")])
        self.assertNotEqual(prepare_data(self.root), folder)

    def test_inputs_are_frozen_when_crawler_reexports_and_archive_tampering_is_detected(self):
        original = raw_snapshot(self.root, "first", [raw_item()])
        original_hash = sha256_file(original)
        folder = prepare_data(self.root)
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        archive = folder / manifest["inputs"][0]["archived_path"]
        raw_snapshot(self.root, "first", [raw_item(price_raw="460 triệu")])
        self.assertEqual(sha256_file(archive), original_hash)
        self.assertTrue(quality_report(folder)["inputs_archived"])
        self.assertNotEqual(prepare_data(self.root), folder)
        archive.write_text("tampered", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Archived input hash mismatch"):
            quality_report(folder)

    def test_cli_rejects_invalid_ids_and_supports_preparation_and_audit(self):
        with patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(main(["prepare-data", "--data-dir", str(self.root), "--run-id", "../bad"]), 1)
            self.assertEqual(main(["quality", "--data-dir", str(self.root), "--dataset-id", "../bad"]), 1)
            raw_snapshot(self.root, "first", [raw_item()])
            self.assertEqual(main(["prepare-data", "--data-dir", str(self.root), "--run-id", "first"]), 0)
            dataset_id = next((self.root / "ml").iterdir()).name
            self.assertEqual(main(["quality", "--data-dir", str(self.root), "--dataset-id", dataset_id]), 0)


if __name__ == "__main__":
    unittest.main()
