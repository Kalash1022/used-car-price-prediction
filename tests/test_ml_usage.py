from unittest.mock import patch

from car_price_ml.holdout import build_holdout
from car_price_ml.holdout_evaluation import evaluate_holdout
from car_price_ml.development import prepare_development
from car_price_ml.listing_review import review_listings
from car_price_ml.data import verify_dataset
from car_price_ml.main import main
from car_price_ml.quality import quality_report, read_rows
from car_price_ml.refitting import refit
from car_price_ml.training import evaluate, train
from car_price_ml.usage import build_usage, check_usage, load_usage
from tests.test_ml_refit import ProjectFixture


class UsageTests(ProjectFixture):
    def test_discovers_reserved_groups_and_cv_without_scoring(self):
        with patch("car_price_ml.training.score_models", side_effect=AssertionError("Must not score")):
            result = build_usage(self.data, self.root)
        self.assertEqual(result["summary"]["groups"], 61)
        self.assertEqual(result["summary"]["groups_by_role"], {
            "seen_accepted": 60, "seen_excluded": 1, "train": 42, "validation": 9,
            "development": 51, "test_reserved": 9})
        self.assertEqual(result["summary"]["development_test_conflicts"], [])
        decision = check_usage(result["id"], self.dataset.name, "development", self.data, self.root)
        self.assertEqual(decision["blocked_group_count"], 9)
        self.assertFalse(decision["allowed"])
        self.assertEqual(check_usage(result["id"], self.dataset.name, "fresh-test", self.data, self.root)["blocked_group_count"], 60)

    def test_refit_holdout_and_old_test_exposure_survive_new_observation_ids(self):
        fitted = refit(self.cv["cv_id"], self.data, self.root)
        policy = self.policy()
        new_dataset = self.add_fresh(policy["id"])
        holdout = build_holdout(policy["id"], new_dataset.name, self.data)
        evaluate_holdout(fitted["run_id"], holdout["id"], self.data, self.root)
        evaluate(self.source["run_id"], self.data, self.root, "test")
        result = build_usage(self.data, self.root)
        self.assertEqual(result["summary"]["groups"], 67)
        self.assertEqual(result["summary"]["groups_by_role"]["test_reserved"], 13)
        self.assertEqual(result["summary"]["groups_by_role"]["test_exposed"], 13)
        self.assertEqual(result["summary"]["groups_by_role"]["known_before_holdout"], 61)
        self.assertEqual(result["summary"]["development_test_conflicts"], [])
        self.assertEqual(check_usage(result["id"], new_dataset.name, "development", self.data, self.root)["blocked_group_count"], 13)
        self.assertEqual(load_usage(result["id"], self.data)[0], result)

    def test_reproducible_and_verifiable_without_live_sources(self):
        first = build_usage(self.data, self.root)
        second = build_usage(self.data, self.root)
        self.assertEqual(first, second)
        experiment = self.root / "experiments" / self.source["run_id"] / "manifest.json"
        experiment.write_text("Changed live source", encoding="utf-8")
        self.assertEqual(load_usage(first["id"], self.data)[0], first)
        with self.assertRaisesRegex(ValueError, "stale"):
            check_usage(first["id"], self.dataset.name, "development", self.data, self.root)

    def test_stale_ledger_is_rejected_after_test_is_exposed(self):
        first = build_usage(self.data, self.root)
        evaluate(self.source["run_id"], self.data, self.root, "test")
        with self.assertRaisesRegex(ValueError, "stale"):
            check_usage(first["id"], self.dataset.name, "development", self.data, self.root)
        new = build_usage(self.data, self.root)
        self.assertNotEqual(new["id"], first["id"])
        self.assertEqual(new["summary"]["groups_by_role"]["test_exposed"], 9)

    def test_tampered_inputs_and_partial_experiments_are_rejected(self):
        result = build_usage(self.data, self.root)
        file = self.data / "reviews" / result["id"] / "groups.json"
        file.write_text("[]", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            load_usage(result["id"], self.data)
        (self.root / "experiments" / "interrupted").mkdir()
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            build_usage(self.data, self.root)

    def test_written_test_result_counts_as_exposed_even_before_metadata_update(self):
        first = build_usage(self.data, self.root)
        path = self.root / "experiments" / self.source["run_id"] / "manifest.json"
        before = path.read_bytes()
        evaluate(self.source["run_id"], self.data, self.root, "test")
        path.write_bytes(before)  # Simulate interruption after writing a result.
        with self.assertRaisesRegex(ValueError, "stale"):
            check_usage(first["id"], self.dataset.name, "development", self.data, self.root)
        self.assertEqual(build_usage(self.data, self.root)["summary"]["groups_by_role"]["test_exposed"], 9)

    def test_cli_exit_codes_and_invalid_ids(self):
        args = ["--data-dir", str(self.data), "--output-dir", str(self.root)]
        with patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(main(["build-usage", *args]), 0)
            usage = build_usage(self.data, self.root)["id"]
            self.assertEqual(main(["verify-usage", "--data-dir", str(self.data), "--usage-id", usage]), 0)
            self.assertEqual(main(["check-usage", *args, "--usage-id", usage,
                                   "--dataset-id", self.dataset.name, "--purpose", "development"]), 2)
            self.assertEqual(main(["verify-usage", "--usage-id", "../bad"]), 1)

    def test_prepare_development_versions_exclusions_and_train_requires_preflight(self):
        usage = build_usage(self.data, self.root)
        review = review_listings(self.dataset.name, usage["id"], self.data)
        prepared = prepare_development(self.dataset.name, usage["id"], review["id"], self.data, self.root)
        self.assertNotEqual(prepared, self.dataset)
        manifest = verify_dataset(prepared)
        self.assertEqual((manifest["accepted"], manifest["excluded"]), (51, 10))
        self.assertEqual(quality_report(prepared)["excluded_by_reason"]["historical_test_group"], 9)
        self.assertEqual(prepare_development(self.dataset.name, usage["id"], review["id"], self.data, self.root), prepared)
        self.assertTrue(check_usage(usage["id"], prepared.name, "development", self.data, self.root)["allowed"])
        source_groups = {row["group_id"] for row in read_rows(self.dataset / "observations.csv")}
        prepared_groups = {row["group_id"] for row in read_rows(prepared / "observations.csv")}
        blocked = set(check_usage(usage["id"], self.dataset.name, "development", self.data, self.root)["blocked_groups"])
        self.assertEqual(prepared_groups, source_groups - blocked)
        with patch("car_price_ml.training.Preprocessor.fit_transform", side_effect=AssertionError("Must check before fitting")):
            with self.assertRaisesRegex(ValueError, "supply --usage-id"):
                train(prepared.name, self.data, self.root, min_samples=3)
            with self.assertRaisesRegex(ValueError, "protected"):
                train(self.dataset.name, self.data, self.root, min_samples=3, usage_id=usage["id"])
        result = train(prepared.name, self.data, self.root, min_samples=3, usage_id=usage["id"],
                       max_iterations=2, forest_estimators=1, plots=False)
        self.assertTrue(result["usage_preflight"]["allowed"])
        self.assertEqual(result["partition_sizes"], {"train": 36, "validation": 8, "test": 7})
