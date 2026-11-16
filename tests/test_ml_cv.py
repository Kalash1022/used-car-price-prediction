import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    import numpy as np
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("Install requirements-ml.txt to run CV tests") from exc

from car_crawler.pipelines.csv_writer import RAW_SCHEMA, atomic_csv
from car_price_ml.cross_validation import cross_validate, load_cv, normalize_candidates, verify_cv_predictions
from car_price_ml.data import prepare_data
from car_price_ml.evaluation import regression_metrics
from car_price_ml.main import main
from car_price_ml.quality import read_rows
from car_price_ml.splitting import group_kfold, validate_folds
from car_price_ml.training import load_run, train


class GroupFoldTests(unittest.TestCase):
    def test_groups_balanced_disjoint_reproducible_and_row_order_independent(self):
        rows = [{"observation_id": f"obs_{i}_{j}", "group_id": str(i)} for i in range(12) for j in range(i % 4 + 1)]
        folds = group_kfold(rows, 4)
        self.assertEqual(folds, group_kfold(list(reversed(rows)), 4))
        self.assertNotEqual(folds, group_kfold(rows, 4, seed=7))
        self.assertEqual(sum(len(fold["validation"]) for fold in folds), len(rows))
        for fold in folds:
            index = {row["observation_id"]: row["group_id"] for row in rows}
            self.assertFalse({index[i] for i in fold["train"]} & {index[i] for i in fold["validation"]})
        sizes = [len(fold["validation"]) for fold in folds]
        self.assertLessEqual(max(sizes) - min(sizes), 4)

    def test_invalid_counts_duplicate_ids_and_tampered_complements(self):
        rows = [{"observation_id": str(i), "group_id": str(i // 2)} for i in range(8)]
        for number in (1, 5, True, 2.5):
            with self.assertRaises(ValueError):
                group_kfold(rows, number)
        with self.assertRaises(ValueError):
            group_kfold(rows + [rows[0]], 3)
        folds = group_kfold(rows, 3)
        folds[0]["train"].append(folds[0]["validation"][0])
        with self.assertRaises(ValueError):
            validate_folds(rows, folds)
        with self.assertRaises(ValueError):
            group_kfold([{"observation_id": "x"}], 2)


class CrossValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        self.raw = [{"source": "bonbanh", "listing_id": str(i + 1), "url": f"https://bonbanh.com/xe-example-{i + 1}",
                     "title": "Xe Toyota Vios Base 2020", "brand": "Toyota" if i % 2 else "Honda", "model": "Vios",
                     "trim": "Base", "year": 2010 + i % 15, "price_raw": (200 + 30 * (i % 17)) * 1_000_000,
                     "mileage_raw": (i + 1) * 1000, "fuel": "Xăng 1.5 L", "body_type": "Sedan",
                     "location": "Hà Nội", "crawl_time": "2026-11-12T00:00:00Z", "condition": "used",
                     "seats": 5, "engine_capacity_l": 1.5} for i in range(60)]
        self.config = {"schema_version": 1, "candidates": [
            {"name": "global", "model": "global_median"},
            {"name": "grouped", "model": "grouped_median", "params": {"min_group_size": 3}},
            {"name": "linear", "model": "linear_regression", "params": {"max_iterations": 100}},
            {"name": "tree", "model": "decision_tree", "params": {"max_depth": 3}},
            {"name": "forest", "model": "random_forest", "params": {"n_estimators": 3, "max_depth": 3}},
        ]}
        self.source = self.prepare_source()

    def tearDown(self):
        self.temp.cleanup()

    def prepare_source(self):
        atomic_csv(self.data / "raw" / "bonbanh_cv_synthetic.csv", RAW_SCHEMA,
                   ({**record, "raw_json": record} for record in self.raw))
        dataset = prepare_data(self.data)
        return train(dataset.name, self.data, self.root, min_samples=3, max_iterations=10,
                     forest_estimators=2, plots=False)

    def cv(self, source=None):
        return cross_validate((source or self.source)["run_id"], self.data, self.root, n_splits=4, config=self.config)

    def state(self, metadata, name, fold=0):
        return json.loads((self.root / "experiments" / metadata["cv_id"] / "fold_models" /
                           f"fold_{fold:02d}" / (name + ".json")).read_text(encoding="utf-8"))

    def test_oof_coverage_weighted_metrics_and_saved_fold_predictions(self):
        source_path = self.root / "experiments" / self.source["run_id"] / "manifest.json"
        before = source_path.read_bytes()
        result = self.cv()
        self.assertEqual(source_path.read_bytes(), before)
        self.assertEqual((result["development_samples"], result["excluded_test_samples"]), (51, 9))
        self.assertFalse(result["excluded_test_evaluated_by_cv"])
        metadata, plan, metrics = load_cv(result["cv_id"], self.root)
        self.assertEqual(verify_cv_predictions(result["cv_id"], self.data, self.root)["fold_models_verified"], 20)
        excluded = set(plan["excluded_ids"])
        rows = read_rows(self.root / "experiments" / result["cv_id"] / "oof_predictions.csv")
        self.assertEqual(len(rows), 51 * 5)
        self.assertFalse(excluded & {row["observation_id"] for row in rows})
        for name in metrics:
            current = [row for row in rows if row["candidate"] == name]
            direct = regression_metrics([float(row["actual_price_vnd"]) for row in current],
                                        [float(row["predicted_price_vnd"]) for row in current])
            self.assertEqual(metrics[name]["pooled_oof"], direct)
            weighted = sum(fold["validation"]["mae_vnd"] * fold["validation_samples"] for fold in metrics[name]["folds"]) / 51
            self.assertAlmostEqual(direct["mae_vnd"], weighted, places=6)
            self.assertAlmostEqual(metrics[name]["fold_summary"]["mae_vnd"]["std"],
                                   np.std([fold["validation"]["mae_vnd"] for fold in metrics[name]["folds"]]), places=6)
        expected = min(metrics, key=lambda name: (metrics[name]["pooled_oof"]["mae_vnd"], name))
        self.assertEqual(metadata["selected_candidate"], expected)

    def test_each_fold_fits_preprocessing_on_its_training_rows(self):
        result = self.cv()
        _, plan, metrics = load_cv(result["cv_id"], self.root)
        rows = read_rows(self.data / "ml" / self.source["dataset_id"] / "observations.csv")
        index = {row["observation_id"]: row for row in rows}
        for fold in plan["folds"]:
            state = self.state(result, "linear", fold["fold"])
            mileage = [float(index[i]["mileage"]) for i in fold["train"]]
            self.assertEqual(state["preprocessing"]["medians"]["mileage"], float(np.median(mileage)))
            self.assertEqual(state["preprocessing"]["fit_sample_count"], len(fold["train"]))
            self.assertEqual(metrics["linear"]["folds"][fold["fold"]]["preprocessing_fit_sample_count"], len(fold["train"]))

    def test_poisoning_source_test_does_not_change_any_cv_model_or_oof_result(self):
        first = self.cv()
        _, plan, first_metrics = load_cv(first["cv_id"], self.root)
        _, _, source_split = load_run(self.source["run_id"], self.root)
        rows = read_rows(self.data / "ml" / self.source["dataset_id"] / "observations.csv")
        excluded = set(source_split["partitions"]["test"])
        listings = {row["listing_id"] for row in rows if row["observation_id"] in excluded}
        for raw in self.raw:
            if raw["listing_id"] in listings:
                raw.update(price_raw=10 ** 13, mileage_raw=10 ** 9, brand="SOURCE_TEST_ONLY")
        second_source = self.prepare_source()
        second = self.cv(second_source)
        _, second_plan, second_metrics = load_cv(second["cv_id"], self.root)
        self.assertEqual(plan["folds"], second_plan["folds"])
        self.assertEqual(first_metrics, second_metrics)
        for candidate in self.config["candidates"]:
            for fold in range(4):
                self.assertEqual(self.state(first, candidate["name"], fold), self.state(second, candidate["name"], fold))
        for name in ("oof_predictions.csv", "metrics.json", "candidates.json"):
            self.assertEqual((self.root / "experiments" / first["cv_id"] / name).read_bytes(),
                             (self.root / "experiments" / second["cv_id"] / name).read_bytes())

    def test_poisoning_fold_validation_does_not_affect_that_folds_fitted_state(self):
        first = self.cv()
        _, plan, _ = load_cv(first["cv_id"], self.root)
        rows = read_rows(self.data / "ml" / self.source["dataset_id"] / "observations.csv")
        validation = set(plan["folds"][0]["validation"])
        listings = {row["listing_id"] for row in rows if row["observation_id"] in validation}
        for raw in self.raw:
            if raw["listing_id"] in listings:
                raw.update(price_raw=10 ** 13, mileage_raw=10 ** 9, brand="FOLD_VALIDATION_ONLY")
        second = self.cv(self.prepare_source())
        for candidate in self.config["candidates"]:
            state = self.state(second, candidate["name"])
            self.assertEqual(self.state(first, candidate["name"]), state)
            self.assertNotIn("FOLD_VALIDATION_ONLY", json.dumps(state["preprocessing"]))

    def test_repeated_cv_is_deterministic_and_artifact_tampering_is_rejected(self):
        first, second = self.cv(), self.cv()
        self.assertEqual(first["pooled_scores"], second["pooled_scores"])
        first_metadata, first_plan, first_metrics = load_cv(first["cv_id"], self.root)
        second_metadata, second_plan, second_metrics = load_cv(second["cv_id"], self.root)
        self.assertEqual(first_plan, second_plan)
        self.assertEqual(first_metrics, second_metrics)
        self.assertEqual(first_metadata["artifacts"]["oof_predictions.csv"], second_metadata["artifacts"]["oof_predictions.csv"])
        path = self.root / "experiments" / first["cv_id"] / "fold_models" / "fold_00" / "tree.json"
        path.write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            load_cv(first["cv_id"], self.root)

    def test_cli_cv_and_verification_and_invalid_config(self):
        config_path = self.root / "candidates.json"
        config_path.write_text(json.dumps({"schema_version": 1, "candidates": self.config["candidates"][:1]}), encoding="utf-8")
        with patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(main(["cross-validate", "--run-id", self.source["run_id"], "--data-dir", str(self.data),
                                   "--output-dir", str(self.root), "--folds", "3", "--config", str(config_path)]), 0)
            cv_id = next(path.name for path in (self.root / "experiments").iterdir() if path.name.startswith("cv_"))
            self.assertEqual(main(["verify-cv", "--cv-id", cv_id, "--data-dir", str(self.data), "--output-dir", str(self.root)]), 0)
            self.assertEqual(main(["verify-cv", "--cv-id", "../bad"]), 1)
            config_path.write_text("{}", encoding="utf-8")
            self.assertEqual(main(["cross-validate", "--run-id", self.source["run_id"], "--output-dir", str(self.root),
                                   "--config", str(config_path)]), 1)

    def test_invalid_candidate_configuration_and_seed(self):
        for candidate in ({"name": "bad", "model": "unknown"}, {"name": "../bad", "model": "decision_tree"},
                          {"name": "bad", "model": "random_forest", "params": {"seed": 1}},
                          {"name": "bad", "model": "linear_regression", "params": {"ridge": -1}},
                          {"name": "bad", "model": "linear_regression", "typo": 1},
                          {"name": "bad", "model": "decision_tree", "preprocessing": {"min_category_count": True}}):
            with self.assertRaises(ValueError):
                normalize_candidates({"schema_version": 1, "candidates": [candidate]})
        with self.assertRaises(ValueError):
            normalize_candidates({"schema_version": 1, "candidates": [self.config["candidates"][0]] * 2})
        for seed in (-1, True, 2 ** 32):
            with self.assertRaises(ValueError):
                cross_validate(self.source["run_id"], self.data, self.root, seed=seed)
        example = json.loads((Path(__file__).resolve().parents[1] / "examples/cv_candidates.json").read_text(encoding="utf-8"))
        self.assertEqual(normalize_candidates(), normalize_candidates(example))


if __name__ == "__main__":
    unittest.main()
