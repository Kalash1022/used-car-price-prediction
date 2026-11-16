import json
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    import numpy as np
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("Install requirements-ml.txt to run model tests") from exc

from car_crawler.pipelines.csv_writer import RAW_SCHEMA, atomic_csv
from car_price_ml.data import prepare_data
from car_price_ml.main import main
from car_price_ml.prediction import predict, prediction_record
from car_price_ml.quality import read_rows
from car_price_ml.splitting import group_split, save_split
from car_price_ml.training import evaluate, load_run, predictions, train


class TrainingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        self.raw = []
        for i in range(60):
            year = 2010 + i % 15
            brand = ("Toyota", "Honda", "Ford")[i % 3]
            self.raw.append({"source": "bonbanh", "listing_id": str(i + 1),
                             "url": f"https://bonbanh.com/xe-example-{i + 1}",
                             "title": f"Xe {brand} Vios 1.5 G {year}", "brand": brand, "model": "Vios",
                             "year": year, "price_raw": (200 + 50 * (year - 2009) + (i % 3) * 100) * 1_000_000,
                             "mileage_raw": (i + 1) * 1000, "fuel": "Xăng 1.5 L", "body_type": "Sedan",
                             "location": "Hà Nội", "crawl_time": "2026-11-12T00:00:00Z",
                             "condition": "used", "seats": "5 chỗ", "engine_capacity_l": 1.5})
        self.dataset = self.prepare()

    def tearDown(self):
        self.temp.cleanup()

    def prepare(self):
        atomic_csv(self.data / "raw" / "bonbanh_synthetic.csv", RAW_SCHEMA,
                   ({**record, "raw_json": record} for record in self.raw))
        return prepare_data(self.data)

    def fitted(self, dataset=None):
        return train((dataset or self.dataset).name, self.data, self.root, min_samples=3,
                     max_iterations=1500, min_category_count=1, min_group_size=3, plots=False, forest_estimators=5)

    def test_end_to_end_artifacts_split_save_load_and_validation_evaluation(self):
        result = self.fitted()
        self.assertEqual(result["partition_sizes"], {"train": 42, "validation": 9, "test": 9})
        self.assertFalse(result["test_evaluated"])
        self.assertEqual(set(result["validation_scores"]), {"global_median", "grouped_median", "linear_regression", "decision_tree", "random_forest"})
        metadata, bundle, split = load_run(result["run_id"], self.root)
        self.assertEqual(bundle["preprocessing"]["fit_sample_count"], 42)
        self.assertEqual(metadata["seed"], 42)
        self.assertEqual(evaluate(result["run_id"], self.data, self.root)["scores"], result["validation_scores"])
        self.assertTrue((self.root / "experiments" / result["run_id"] / "train_eda.json").is_file())
        report = (self.root / "experiments" / result["run_id"] / "report.md").read_text(encoding="utf-8")
        self.assertIn("global_median", report)
        self.assertIn("grouped_median", report)
        self.assertIn("Giảm MAE", report)
        _, split_path = save_split(self.dataset, self.data)
        original = split_path.read_bytes()
        self.assertEqual(save_split(self.dataset, self.data)[0]["split_id"], split["split_id"])
        self.assertEqual(split_path.read_bytes(), original)

    def test_poisoned_test_values_do_not_change_preprocessing_models_or_validation_metrics(self):
        first = self.fitted()
        _, bundle_first, _ = load_run(first["run_id"], self.root)
        rows = read_rows(self.dataset / "observations.csv")
        split = group_split(rows)
        test_ids = set(split["partitions"]["test"])
        test_listings = {row["listing_id"] for row in rows if row["observation_id"] in test_ids}
        for raw in self.raw:
            if raw["listing_id"] in test_listings:
                raw["price_raw"] = 10 ** 14
                raw["brand"] = "HOLDOUT_ONLY"
        second = self.fitted(self.prepare())
        _, bundle_second, _ = load_run(second["run_id"], self.root)
        self.assertEqual(bundle_first["preprocessing"], bundle_second["preprocessing"])
        self.assertEqual(bundle_first["models"], bundle_second["models"])
        self.assertEqual(first["validation_scores"], second["validation_scores"])
        self.assertNotIn("HOLDOUT_ONLY", json.dumps(bundle_second["preprocessing"]))

    @unittest.skipUnless(importlib.util.find_spec("matplotlib"), "Matplotlib is needed for plots")
    def test_training_exports_png_plots_without_evaluating_test(self):
        with patch.dict(os.environ, {"MPLCONFIGDIR": str(self.root / "matplotlib")}):
            result = train(self.dataset.name, self.data, self.root, min_samples=3,
                           max_iterations=2, plots=True, forest_estimators=3)
        folder = self.root / "experiments" / result["run_id"]
        for name in ("training_loss.png", "train_price_distribution.png", "validation_diagnostics.png"):
            content = (folder / name).read_bytes()
            self.assertTrue(content.startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertGreater(len(content), 1000)
        self.assertFalse(result["test_evaluated"])

    def test_prediction_uses_saved_pipeline_and_valuation_time_and_rejects_invalid_scope(self):
        result = self.fitted()
        raw = {"brand": "Toyota", "model": "Vios", "trim": "1.5 G", "year": 2020, "mileage": 40000,
               "fuel": "Xăng", "engine_capacity_l": 1.5, "condition": "used", "seats": 5, "body_type": "Sedan"}
        output = predict(result["run_id"], raw, self.root, "2026-11-12T00:00:00Z", "linear_regression")
        self.assertEqual(output["car_age"], 6)
        self.assertGreater(output["estimated_asking_price_vnd"], 0)
        _, bundle, _ = load_run(result["run_id"], self.root)
        item = prediction_record(raw, "2026-11-12T00:00:00Z")
        expected = predictions(bundle, [item])["linear_regression"][0]
        self.assertEqual(output["estimated_asking_price_vnd"], round(expected))
        for name in ("decision_tree", "random_forest"):
            output = predict(result["run_id"], raw, self.root, "2026-11-12T00:00:00Z", name)
            self.assertEqual(output["estimated_asking_price_vnd"], round(predictions(bundle, [item])[name][0]))
        for bad in ({**raw, "condition": "new"}, {**raw, "seats": 29}, {**raw, "year": 2027},
                    {**raw, "mileage_raw": "Không rõ", "mileage": None}):
            with self.assertRaises(ValueError):
                prediction_record(bad, "2026-11-12T00:00:00Z")

    def test_test_evaluation_is_explicit_and_does_not_reselect_the_model(self):
        result = self.fitted()
        evaluated = evaluate(result["run_id"], self.data, self.root, partition="test")
        metadata, bundle, _ = load_run(result["run_id"], self.root)
        self.assertEqual(evaluated["partition"], "test")
        self.assertTrue(metadata["test_evaluated"])
        self.assertEqual(bundle["selected_model"], result["selected_model"])

    def test_corrupt_model_is_rejected_and_default_training_requires_500_samples(self):
        with self.assertRaisesRegex(ValueError, "at least 500"):
            train(self.dataset.name, self.data, self.root, plots=False)
        result = self.fitted()
        path = self.root / "saved_models" / result["run_id"] / "bundle.json"
        path.write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            load_run(result["run_id"], self.root)

    def test_cli_split_train_evaluate_predict_and_invalid_ids(self):
        with patch("sys.stdout"), patch("sys.stderr"):
            self.assertEqual(main(["split", "--data-dir", str(self.data), "--dataset-id", self.dataset.name]), 0)
            self.assertEqual(main(["train", "--data-dir", str(self.data), "--dataset-id", self.dataset.name,
                                   "--output-dir", str(self.root), "--allow-small-data", "--max-iterations", "20", "--no-plots", "--forest-estimators", "3"]), 0)
            run_id = next((self.root / "saved_models").iterdir()).name
            self.assertEqual(main(["evaluate", "--data-dir", str(self.data), "--output-dir", str(self.root), "--run-id", run_id]), 0)
            input_path = self.root / "input.json"
            input_path.write_text(json.dumps({"brand": "Toyota", "model": "Vios", "year": 2020, "condition": "used", "seats": 5}), encoding="utf-8")
            self.assertEqual(main(["predict", "--output-dir", str(self.root), "--run-id", run_id, "--input", str(input_path),
                                   "--observed-at", "2026-11-12T00:00:00Z", "--model", "global_median"]), 0)
            self.assertEqual(main(["split", "--dataset-id", "../bad"]), 1)


if __name__ == "__main__":
    unittest.main()
