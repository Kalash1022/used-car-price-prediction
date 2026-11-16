import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from car_crawler.pipelines.csv_writer import RAW_SCHEMA, atomic_csv
from car_price_ml.audit import audit_data, verify_audit
from car_price_ml.data import prepare_data, sha256_file
from car_price_ml.main import main
from car_price_ml.quality import read_rows


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.data = Path(self.temp.name) / "data"
        self.snapshot = "audit_synthetic"
        self.time = "2026-11-12T00:00:00Z"
        raw = [{"source": "bonbanh", "listing_id": str(i + 1), "url": f"https://bonbanh.com/xe-toyota-vios-2020-{i + 1}",
                "title": "Xe Toyota Vios 2020", "brand": "Toyota", "model": "Vios", "year": 2020,
                "price_raw": "300 Triệu", "mileage_raw": mileage, "fuel": "Xăng 1.5 L", "seller_type": "dealer",
                "condition": "used", "seats": 5, "crawl_time": self.time} for i, mileage in enumerate(("25 Km", "0 Km", "1600 Km"))]
        self.raw = raw
        atomic_csv(self.data / "raw" / f"bonbanh_{self.snapshot}.csv", RAW_SCHEMA,
                   ({**row, "raw_json": row} for row in raw))
        self.dataset = prepare_data(self.data)

    def tearDown(self):
        self.temp.cleanup()

    def save_html(self, index, mileage, fetched_at=None):
        raw = self.raw[index]
        digest = hashlib.sha256(raw["url"].encode("utf-8")).hexdigest()
        folder = self.data / "raw" / "responses" / "bonbanh" / self.snapshot
        folder.mkdir(parents=True, exist_ok=True)
        body, meta = folder / (digest + ".html"), folder / (digest + ".meta.json")
        body.write_text('<html><h1>Xe Toyota Vios 2020 - 300 Triệu</h1><div class="box_car_detail">'
                        '<div class="row"><span class="label">Số Km đã đi:</span><span class="inp">'
                        + mileage + '</span></div></div></html>', encoding="utf-8")
        meta.write_text(json.dumps({"url": raw["url"], "status": 200, "encoding": "utf-8",
                                    "fetched_at": fetched_at or self.time}), encoding="utf-8")
        return body, meta

    def test_raw_and_html_match_and_zero_is_retained_without_correction(self):
        self.save_html(0, "25 Km")
        self.save_html(1, "0 Km")
        original = sha256_file(self.dataset / "observations.csv")
        result = audit_data(self.dataset.name, self.data)
        self.assertEqual(result["summary"], {"flagged_samples": 2, "zero_mileage_samples": 1,
                         "raw_status": {"matches": 2}, "html_status": {"matches": 2},
                         "automatically_corrected_samples": 0, "needs_manual_review": 2})
        rows = read_rows(self.data / "audits" / result["audit_id"] / "low_mileage.csv")
        self.assertEqual({row["dataset_mileage_km"] for row in rows}, {"0", "25"})
        self.assertEqual({row["raw_mileage_text"] for row in rows}, {"0 Km", "25 Km"})
        self.assertEqual(sha256_file(self.dataset / "observations.csv"), original)
        self.assertEqual(verify_audit(result["audit_id"], self.data), result)
        self.assertFalse(result["uses_prices_or_model_errors"])

    def test_html_missing_or_wrong_observation_is_reported(self):
        self.save_html(0, "25 Km", "2025-01-01T00:00:00Z")
        result = audit_data(self.dataset.name, self.data)
        self.assertEqual(result["summary"]["raw_status"], {"matches": 2})
        self.assertEqual(result["summary"]["html_status"], {"metadata_mismatch": 1, "missing": 1})

    def test_source_disagreement_and_unreadable_html_are_not_silently_accepted(self):
        self.save_html(0, "25000 Km")
        body, _ = self.save_html(1, "0 Km")
        body.write_text("<html>Incomplete</html>", encoding="utf-8")
        result = audit_data(self.dataset.name, self.data)
        self.assertEqual(result["summary"]["html_status"], {"mismatch": 1, "parse_error": 1})
        self.assertEqual(result["summary"]["automatically_corrected_samples"], 0)

    def test_evidence_is_frozen_and_tampering_with_audit_input_is_detected(self):
        body, _ = self.save_html(0, "25 Km")
        result = audit_data(self.dataset.name, self.data)
        body.write_text("Changed live response", encoding="utf-8")
        self.assertEqual(verify_audit(result["audit_id"], self.data), result)
        evidence = next(item for item in result["inputs"] if item["path"].endswith(".html"))
        archived = self.data / "audits" / result["audit_id"] / evidence["archived_path"]
        archived.write_text("Changed frozen response", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            verify_audit(result["audit_id"], self.data)

    def test_cli_audit_and_verify_and_invalid_ids(self):
        with patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(main(["audit-data", "--dataset-id", self.dataset.name, "--data-dir", str(self.data)]), 0)
            audit_id = next(path.name for path in (self.data / "audits").iterdir() if path.name.startswith("audit_"))
            self.assertEqual(main(["verify-audit", "--audit-id", audit_id, "--data-dir", str(self.data)]), 0)
            self.assertEqual(main(["audit-data", "--dataset-id", "../bad"]), 1)
            self.assertEqual(main(["verify-audit", "--audit-id", "../bad"]), 1)


if __name__ == "__main__":
    unittest.main()
