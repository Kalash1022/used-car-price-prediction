import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from car_price_ml.data import prepare_data, sha256_file
from car_price_ml.development import prepare_development
from car_price_ml.listing_review import (candidate_quarantine, duplicate_candidates,
                                       load_listing_review, review_listings)
from car_price_ml.main import main
from car_price_ml.quality import read_rows
from car_price_ml.usage import build_usage, check_usage
from tests.test_ml_data import raw_item, raw_snapshot


class ListingReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        self.raw = [raw_item(str(i + 1), mileage_raw=mileage, seller_type="dealer" if i == 0 else None,
                             transmission="Số tự động", body_type="Sedan", location="Hà Nội")
                    for i, mileage in enumerate(("25000 Km", "25000 Km", "0 Km", None))]
        self.paths = []
        for raw in self.raw:
            digest = hashlib.sha256(raw["url"].encode()).hexdigest()
            folder = self.data / "raw" / "responses" / "bonbanh" / "review"
            folder.mkdir(parents=True, exist_ok=True)
            body, meta = folder / (digest + ".html"), folder / (digest + ".meta.json")
            contact = '<div class="contact-box"><a href="https://salon-example.bonbanh.com">Salon</a></div>' if raw["seller_type"] else ''
            body.write_text('<h1>Xe Toyota Vios G CVT 2023 - 450 Triệu</h1><div class="box_car_detail"></div>'
                            + contact + f'<a class="highslide" href="https://s.bonbanh.com/uploads/users/123/car/{raw["listing_id"]}/photo.jpg">'
                            '<img src="https://s.bonbanh.com/logo.jpg"></a>', encoding="utf-8")
            meta.write_text(json.dumps({"url": raw["url"], "status": 200, "fetched_at": raw["crawl_time"],
                                        "encoding": "utf-8"}), encoding="utf-8")
            self.paths.append((body, meta))
        raw_snapshot(self.data, "review", self.raw)
        self.dataset = prepare_data(self.data)
        self.usage = build_usage(self.data, self.root)["id"]

    def tearDown(self):
        self.temp.cleanup()

    def review(self):
        return review_listings(self.dataset.name, self.usage, self.data)

    def test_seller_evidence_and_positive_mileage_candidates_preserve_data(self):
        before = sha256_file(self.dataset / "observations.csv")
        with patch("requests.sessions.Session.request", side_effect=AssertionError("No requests allowed")):
            result = self.review()
        self.assertEqual(result["summary"]["seller_status"], {"confirmed": 1, "unknown_no_evidence": 3})
        self.assertEqual(result["summary"]["source_status"], {"matches": 4})
        self.assertEqual(result["summary"]["duplicate_candidate_pairs"], 1)
        _, pairs = load_listing_review(result["id"], self.data)
        self.assertEqual({pairs[0]["left_listing_id"], pairs[0]["right_listing_id"]}, {"1", "2"})
        self.assertEqual(pairs[0]["reasons"], ["same_uploader_specs_and_positive_mileage"])
        self.assertFalse(pairs[0]["automatically_merged"])
        self.assertEqual(sha256_file(self.dataset / "observations.csv"), before)
        self.assertEqual(result, self.review())

    def test_photo_evidence_is_not_a_filename_or_logo_match_and_targets_are_unused(self):
        result = self.review()
        folder = self.data / "reviews" / result["id"]
        evidence = {item["group_id"]: item for item in json.loads((folder / "source_evidence.json").read_text(encoding="utf-8"))}
        rows = read_rows(self.dataset / "observations.csv")
        zero = next(row for row in rows if row["listing_id"] == "3")
        missing = next(row for row in rows if row["listing_id"] == "4")
        for item in (zero, missing):
            self.assertEqual(len(evidence[item["group_id"]]["photo_urls"]), 1)
        evidence[zero["group_id"]]["photo_urls"] = evidence[missing["group_id"]]["photo_urls"]
        pairs, _ = duplicate_candidates([zero, missing], evidence, {})
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0]["reasons"], ["shared_car_photo_url_and_core_specs"])
        poisoned = copy.deepcopy([zero, missing])
        for row in poisoned:
            row["price"] = "never_read"
            row["model_error"] = 999999
        self.assertEqual(duplicate_candidates(poisoned, evidence, {}), (pairs, 0))

    def test_wrong_metadata_prevents_use_of_seller_and_gallery(self):
        _, meta = self.paths[0]  # Dealer raw was not backfilled, so uses the saved response.
        value = json.loads(meta.read_text(encoding="utf-8"))
        value["fetched_at"] = "2020-01-01T00:00:00Z"
        meta.write_text(json.dumps(value), encoding="utf-8")
        result = self.review()
        self.assertEqual(result["summary"]["source_status"], {"matches": 3, "metadata_mismatch": 1})
        self.assertEqual(result["summary"]["seller_status"], {"unknown_no_evidence": 3, "unverified_source": 1})
        self.assertEqual(result["summary"]["duplicate_candidate_pairs"], 0)

    def test_frozen_evidence_survives_live_change_but_detects_archived_tampering(self):
        result = self.review()
        self.paths[0][0].write_text("Live response changed", encoding="utf-8")
        self.assertEqual(load_listing_review(result["id"], self.data)[0], result)
        frozen = self.data / "reviews" / result["id"]
        html_path = next(name for name in result["artifacts"] if name.endswith(".html"))
        (frozen / html_path).write_text("Tampered frozen HTML", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            load_listing_review(result["id"], self.data)

    def test_quarantine_is_transitive_and_does_not_merge_groups(self):
        pairs = [{"left_group_id": "a", "right_group_id": "b"},
                 {"left_group_id": "b", "right_group_id": "c"}]
        self.assertEqual(candidate_quarantine(pairs, {"a", "x"}), {"a", "b", "c", "x"})
        self.assertEqual(len(pairs), 2)

    def test_candidate_crossing_development_test_is_reported(self):
        result = self.review()
        folder = self.data / "reviews" / result["id"]
        evidence = {item["group_id"]: item for item in json.loads((folder / "source_evidence.json").read_text(encoding="utf-8"))}
        rows = read_rows(self.dataset / "observations.csv")
        left = next(row for row in rows if row["listing_id"] == "1")
        right = next(row for row in rows if row["listing_id"] == "2")
        roles = {left["group_id"]: {"development"}, right["group_id"]: {"test_reserved"}}
        pairs, _ = duplicate_candidates(rows, evidence, roles)
        self.assertTrue(pairs[0]["crosses_development_test"])
        self.assertEqual(candidate_quarantine(pairs, {right["group_id"]}), {left["group_id"], right["group_id"]})

    def test_development_export_quarantines_candidate_neighbor(self):
        # A frozen fixture ledger reserves one of two candidate listings as Test.
        from car_price_ml.provenance import json_bytes, publish_review
        from car_price_ml.usage import KIND, load_usage
        manifest, entries = load_usage(self.usage, self.data)
        protected = next(entry for entry in entries if entry["listing_id"] == "1")
        protected["memberships"].append({"role": "test_reserved", "reference": "fixture:test"})
        root = self.data / "reviews" / self.usage
        files = {name: (root / name).read_bytes() for name in manifest["artifacts"]}
        files["groups.json"] = json_bytes(entries)
        fixture_usage = publish_review(self.data, KIND, "usage", {
            key: value for key, value in manifest.items() if key not in ("schema_version", "kind", "id", "fingerprint", "artifacts")}, files)
        review = review_listings(self.dataset.name, fixture_usage["id"], self.data)
        prepared = prepare_development(self.dataset.name, fixture_usage["id"], review["id"], self.data, self.root)
        rows = read_rows(prepared / "observations.csv")
        self.assertEqual({row["listing_id"] for row in rows}, {"3", "4"})
        reasons = {row["listing_id"]: json.loads(row["reasons"]) for row in read_rows(prepared / "excluded.csv")}
        self.assertEqual(reasons, {"1": ["historical_test_group"], "2": ["duplicate_candidate_linked_to_test"]})

    def test_nonspecific_shared_photo_is_ignored(self):
        rows, evidence = [], {}
        for i in range(11):
            group = str(i)
            rows.append({"group_id": group, "listing_id": group, "url": "https://bonbanh.com/xe-" + group,
                         "brand": "Toyota", "model": "Vios", "year": "2023"})
            evidence[group] = {"source_status": "matches", "uploader_key": None, "photo_urls": ["reused.jpg"]}
        self.assertEqual(duplicate_candidates(rows, evidence, {}), ([], 1))

    def test_check_usage_binds_review_to_dataset_and_cli(self):
        result = self.review()
        decision = check_usage(self.usage, self.dataset.name, "development", self.data, self.root, result["id"])
        self.assertTrue(decision["allowed"])
        args = ["--data-dir", str(self.data)]
        with patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(main(["review-listings", *args, "--dataset-id", self.dataset.name, "--usage-id", self.usage]), 0)
            self.assertEqual(main(["verify-listings", *args, "--review-id", result["id"]]), 0)
            self.assertEqual(main(["verify-listings", "--review-id", "../bad"]), 1)


if __name__ == "__main__":
    unittest.main()
