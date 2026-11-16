from datetime import datetime, timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    import numpy as np
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("Install requirements-ml.txt to run refit tests") from exc

from car_crawler.pipelines.csv_writer import RAW_SCHEMA, atomic_csv
from car_price_ml.cross_validation import cross_validate
from car_price_ml.data import prepare_data
from car_price_ml.holdout import build_holdout, freeze_holdout, holdout_status, load_holdout, load_policy
from car_price_ml.holdout_evaluation import evaluate_holdout
from car_price_ml.main import main
from car_price_ml.prediction import predict, prediction_record
from car_price_ml.quality import read_rows
from car_price_ml.refitting import load_refit, refit, refit_predictions, verify_refit
from car_price_ml.training import train


class ProjectFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        self.raw = [{"source": "bonbanh", "listing_id": str(i + 1), "url": f"https://bonbanh.com/xe-toyota-vios-2012-{i + 1}",
                     "title": "Xe Toyota Vios 2012", "brand": "Toyota", "model": "Vios", "year": 2012,
                     "condition": "used" if i < 60 else "new", "seats": 5, "fuel": "Xăng 1.5 L",
                     "mileage_raw": (i + 1) * 1000, "price_raw": (200 + i * 10) * 1_000_000,
                     "crawl_time": "2025-01-01T00:00:00Z"} for i in range(61)]
        self.dataset = self.prepare()
        self.source = train(self.dataset.name, self.data, self.root, min_samples=3, max_iterations=3,
                            forest_estimators=1, plots=False)
        self.cv = cross_validate(self.source["run_id"], self.data, self.root, n_splits=3,
                                 config={"schema_version": 1, "candidates": [
                                     {"name": "selected_tree", "model": "decision_tree", "params": {"max_depth": 3}}]})

    def tearDown(self):
        self.temp.cleanup()

    def prepare(self):
        atomic_csv(self.data / "raw" / "bonbanh_refit_synthetic.csv", RAW_SCHEMA,
                   ({**record, "raw_json": record} for record in self.raw))
        return prepare_data(self.data)

    def policy(self):
        return freeze_holdout(self.cv["cv_id"], self.data, self.root, target_samples=4)

    def add_fresh(self, policy_id, count=6):
        policy, _ = load_policy(policy_id, self.data)
        cutoff = datetime.fromisoformat(policy["frozen_at"])
        for i in range(count):
            self.raw.append({**self.raw[0], "listing_id": str(100 + i),
                             "url": f"https://bonbanh.com/xe-toyota-vios-2012-{100 + i}",
                             "crawl_time": (cutoff + timedelta(seconds=i + 1)).isoformat(),
                             "price_raw": (900 - i * 10) * 1_000_000})
        return self.prepare()


class HoldoutTests(ProjectFixture):
    def test_policy_excludes_rejected_known_groups_and_selects_chronologically(self):
        frozen = self.policy()
        policy, excluded = load_policy(frozen["id"], self.data)
        self.assertEqual(len(excluded), 61)
        fresh = self.add_fresh(frozen["id"])
        # A formerly new vehicle is still a known group, even if it later becomes used.
        self.raw.append({**self.raw[60], "condition": "used", "crawl_time": self.raw[-1]["crawl_time"]})
        fresh = self.prepare()
        status = holdout_status(frozen["id"], fresh.name, self.data)
        self.assertEqual(status["eligible_new_groups"], 6)
        self.assertTrue(status["ready"])
        result = build_holdout(frozen["id"], fresh.name, self.data)
        _, restored_policy, rows = load_holdout(result["id"], self.data)
        self.assertEqual([row["listing_id"] for row in rows], ["100", "101", "102", "103"])
        self.assertEqual(restored_policy, policy)
        self.assertFalse(set(row["group_id"] for row in rows) & excluded)
        self.assertGreater(float(rows[0]["price"]), float(rows[-1]["price"]))

    def test_old_observation_times_and_too_few_new_groups_do_not_make_a_test(self):
        frozen = self.policy()
        self.add_fresh(frozen["id"], count=3)
        policy, _ = load_policy(frozen["id"], self.data)
        self.raw.append({**self.raw[-1], "listing_id": "999", "url": "https://bonbanh.com/xe-toyota-vios-2012-999",
                         "crawl_time": policy["frozen_at"]})
        fresh = self.prepare()
        self.assertEqual(holdout_status(frozen["id"], fresh.name, self.data)["eligible_new_groups"], 3)
        with self.assertRaisesRegex(ValueError, "4 required"):
            build_holdout(frozen["id"], fresh.name, self.data)
        self.assertFalse(any(path.name.startswith("holdout_") for path in (self.data / "holdouts").iterdir()))

    def test_hash_tampering_and_invalid_sizes_are_rejected(self):
        for count in (1, True, 2.5):
            with self.assertRaises(ValueError):
                freeze_holdout(self.cv["cv_id"], self.data, self.root, count)
        frozen = self.policy()
        path = self.data / "holdouts" / frozen["id"] / "excluded_groups.json"
        path.write_text("[]", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            load_policy(frozen["id"], self.data)


class RefitTests(ProjectFixture):
    def fitted(self):
        return refit(self.cv["cv_id"], self.data, self.root)

    def test_refit_save_load_prediction_and_original_test_exclusion(self):
        result = self.fitted()
        metadata, bundle, ids = load_refit(result["run_id"], self.root)
        self.assertEqual(metadata["fit_samples"], 51)
        self.assertEqual(bundle["preprocessing"]["fit_sample_count"], 51)
        self.assertEqual(len(ids["excluded_original_test_ids"]), 9)
        self.assertFalse(set(ids["group_ids"]) & set(ids["excluded_original_test_groups"]))
        self.assertEqual(bundle["selected_model"], "decision_tree")
        self.assertEqual(bundle["models"]["decision_tree"]["state"]["params"]["max_depth"], 3)
        verified = verify_refit(result["run_id"], self.data, self.root)
        self.assertEqual(verified["models_verified"], 3)
        self.assertEqual(verified["fit_samples_verified"], 51)
        item = {**self.raw[0], "valuation_time": "2026-11-12T00:00:00+07:00"}
        value = predict(result["run_id"], item, self.root)
        expected = refit_predictions(bundle, [prediction_record(item)])["decision_tree"][0]
        self.assertEqual(value["estimated_asking_price_vnd"], round(expected))
        self.assertEqual(value["car_age"], 14)
        with self.assertRaises(ValueError):
            predict(result["run_id"], item, self.root, model_name="random_forest")

    def test_poisoned_original_test_has_no_effect_on_refit_state(self):
        first = self.fitted()
        _, first_bundle, ids = load_refit(first["run_id"], self.root)
        excluded = set(ids["excluded_original_test_ids"])
        listings = {row["listing_id"] for row in read_rows(self.dataset / "observations.csv") if row["observation_id"] in excluded}
        for row in self.raw:
            if row["listing_id"] in listings:
                row.update(price_raw=10 ** 13, mileage_raw=10 ** 9, brand="ORIGINAL_TEST_ONLY")
        new_dataset = self.prepare()
        source = train(new_dataset.name, self.data, self.root, min_samples=3, max_iterations=3, forest_estimators=1, plots=False)
        cv = cross_validate(source["run_id"], self.data, self.root, n_splits=3,
                            config={"schema_version": 1, "candidates": [
                                {"name": "selected_tree", "model": "decision_tree", "params": {"max_depth": 3}}]})
        second = refit(cv["cv_id"], self.data, self.root)
        _, second_bundle, _ = load_refit(second["run_id"], self.root)
        self.assertEqual(first_bundle["preprocessing"], second_bundle["preprocessing"])
        self.assertEqual(first_bundle["models"], second_bundle["models"])

    def test_new_holdout_values_cannot_affect_refit_on_frozen_development(self):
        frozen = self.policy()
        first = self.fitted()
        _, first_bundle, _ = load_refit(first["run_id"], self.root)
        self.add_fresh(frozen["id"])
        for row in self.raw[-6:]:
            row.update(price_raw=10 ** 13, mileage_raw=10 ** 9, brand="NEW_HOLDOUT_ONLY")
        self.prepare()
        second = self.fitted()
        _, second_bundle, _ = load_refit(second["run_id"], self.root)
        self.assertEqual(first_bundle["preprocessing"], second_bundle["preprocessing"])
        self.assertEqual(first_bundle["models"], second_bundle["models"])
        self.assertNotIn("NEW_HOLDOUT_ONLY", json.dumps(second_bundle["preprocessing"]))

    def test_frozen_evaluation_reuses_saved_result_without_recomputing_or_reselecting(self):
        frozen = self.policy()
        result = self.fitted()
        fresh = self.add_fresh(frozen["id"])
        holdout = build_holdout(frozen["id"], fresh.name, self.data)
        evaluated = evaluate_holdout(result["run_id"], holdout["id"], self.data, self.root)
        self.assertEqual(evaluated["n_samples"], 4)
        self.assertEqual(evaluated["selected_model"], "decision_tree")
        self.assertEqual(set(evaluated["scores"]), {"decision_tree", "global_median", "grouped_median"})
        metadata, _, _ = load_refit(result["run_id"], self.root)
        self.assertTrue(metadata["test_evaluated"])
        result_path = self.root / "experiments" / result["run_id"] / "evaluations" / "independent_test.json"
        original = result_path.read_bytes()
        with patch("car_price_ml.holdout_evaluation.refit_scores", side_effect=AssertionError("Test recomputed")):
            self.assertEqual(evaluate_holdout(result["run_id"], holdout["id"], self.data, self.root), evaluated)
        self.assertEqual(result_path.read_bytes(), original)
        other = build_holdout(frozen["id"], fresh.name, self.data)
        with self.assertRaisesRegex(ValueError, "already has a frozen"):
            evaluate_holdout(result["run_id"], other["id"], self.data, self.root)
        record = json.loads(result_path.read_text(encoding="utf-8"))
        record["result"]["n_samples"] = 999
        result_path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            evaluate_holdout(result["run_id"], holdout["id"], self.data, self.root)

    def test_other_cv_policy_and_corrupt_refit_model_are_rejected(self):
        result = self.fitted()
        other_cv = cross_validate(self.source["run_id"], self.data, self.root, n_splits=3,
                                  config={"schema_version": 1, "candidates": [
                                      {"name": "other_tree", "model": "decision_tree", "params": {"max_depth": 1}}]})
        frozen = freeze_holdout(other_cv["cv_id"], self.data, self.root, target_samples=4)
        fresh = self.add_fresh(frozen["id"])
        holdout = build_holdout(frozen["id"], fresh.name, self.data)
        with self.assertRaisesRegex(ValueError, "does not match"):
            evaluate_holdout(result["run_id"], holdout["id"], self.data, self.root)
        model = self.root / "saved_models" / result["run_id"] / "bundle.json"
        model.write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash/schema"):
            load_refit(result["run_id"], self.root)

    def test_cli_refit_policy_holdout_verification_and_evaluation(self):
        shared = ["--data-dir", str(self.data), "--output-dir", str(self.root)]
        with patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(main(["freeze-holdout", "--cv-id", self.cv["cv_id"], "--target-samples", "4", *shared]), 0)
            policy_id = next(path.name for path in (self.data / "holdouts").iterdir() if path.name.startswith("policy_"))
            self.assertEqual(main(["refit", "--cv-id", self.cv["cv_id"], *shared]), 0)
            run_id = next(path.name for path in (self.root / "saved_models").iterdir() if path.name.startswith("refit_"))
            self.assertEqual(main(["verify-refit", "--run-id", run_id, *shared]), 0)
            fresh = self.add_fresh(policy_id)
            build_args = ["--policy-id", policy_id, "--dataset-id", fresh.name, "--data-dir", str(self.data)]
            self.assertEqual(main(["holdout-status", *build_args]), 0)
            self.assertEqual(main(["build-holdout", *build_args]), 0)
            holdout_id = next(path.name for path in (self.data / "holdouts").iterdir() if path.name.startswith("holdout_"))
            self.assertEqual(main(["verify-holdout", "--holdout-id", holdout_id, "--data-dir", str(self.data)]), 0)
            self.assertEqual(main(["evaluate-holdout", "--run-id", run_id, "--holdout-id", holdout_id, *shared]), 0)
            self.assertEqual(main(["evaluate", "--run-id", run_id, *shared]), 1)
