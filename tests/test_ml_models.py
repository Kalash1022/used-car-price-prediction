import copy
import json
from pathlib import Path
import tempfile
import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("Install requirements-ml.txt to run model tests") from exc

from car_price_ml.evaluation import regression_metrics, subgroup_metrics
from car_price_ml.models.baseline import MedianBaseline
from car_price_ml.models.linear import LinearRegression, loss_and_gradient
from car_price_ml.models.serialization import load_model, save_model
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.splitting import group_split, partition_rows, validate_split


class SplitTests(unittest.TestCase):
    def test_group_disjoint_reproducible_and_independent_of_row_order(self):
        rows = [{"observation_id": f"obs{i}", "group_id": f"car{i // 2}"} for i in range(40)]
        split = group_split(rows)
        self.assertEqual(split, group_split(list(reversed(rows))))
        self.assertNotEqual(split, group_split(rows, seed=7))
        parts = partition_rows(rows, split)
        self.assertEqual([len(parts[name]) for name in ("train", "validation", "test")], [28, 6, 6])
        self.assertEqual(len({row["observation_id"] for part in parts.values() for row in part}), 40)
        tampered = copy.deepcopy(split)
        tampered["partitions"]["test"].append(tampered["partitions"]["train"][0])
        with self.assertRaises(ValueError):
            validate_split(rows, tampered)

    def test_small_and_invalid_split_inputs(self):
        rows = [{"observation_id": str(i), "group_id": str(i)} for i in range(3)]
        self.assertEqual([len(x) for x in group_split(rows)["partitions"].values()], [1, 1, 1])
        with self.assertRaises(ValueError):
            group_split(rows[:2])
        with self.assertRaises(ValueError):
            group_split(rows, ratios=(0.7, 0.2, 0.2))
        with self.assertRaises(ValueError):
            group_split(rows + [rows[0]])


class PreprocessingTests(unittest.TestCase):
    def test_fit_uses_train_only_and_transform_never_refits(self):
        train = [{"mileage": 10, "brand": "Toyota"}, {"mileage": 30, "brand": "Toyota"}]
        obj = Preprocessor(min_category_count=2).fit(train)
        before = obj.to_dict()
        matrix = obj.transform([{"mileage": None, "brand": "BMW", "price": 999999999}])
        names = obj.state["feature_names"]
        self.assertEqual(obj.state["medians"]["mileage"], 20)
        self.assertEqual(matrix[0, names.index("mileage")], 0)
        self.assertEqual(matrix[0, names.index("mileage_missing")], 1)
        self.assertEqual(matrix[0, names.index("brand:UNKNOWN")], 1)
        self.assertNotIn("brand:value:BMW", names)
        self.assertEqual(obj.to_dict(), before)
        np.testing.assert_array_equal(matrix, obj.transform([{"mileage": None, "brand": "BMW", "price": 1}]))
        for prohibited in ("price", "listing_id", "group_id", "url", "crawl_time", "price_segment"):
            self.assertNotIn(prohibited, names)

    def test_rare_missing_and_unseen_categories_are_distinct(self):
        obj = Preprocessor(min_category_count=2).fit([{"brand": "Toyota"}, {"brand": "Honda"}])
        matrix = obj.transform([{"brand": "Toyota"}, {"brand": "Ford"}, {"brand": " "}])
        names = obj.state["feature_names"]
        self.assertEqual(matrix[0, names.index("brand:OTHER")], 1)
        self.assertEqual(matrix[1, names.index("brand:UNKNOWN")], 1)
        self.assertEqual(matrix[2, names.index("brand:MISSING")], 1)
        self.assertTrue(np.isfinite(matrix).all())

    def test_save_load_preserves_feature_order_missing_policy_and_scale(self):
        obj = Preprocessor(min_category_count=1).fit([{"car_age": 1, "brand": "A"}, {"car_age": 3, "brand": "B"}])
        rows = [{"car_age": 5, "mileage": 0, "brand": "C"}]
        restored = Preprocessor.from_dict(json.loads(json.dumps(obj.to_dict())))
        np.testing.assert_array_equal(obj.transform(rows), restored.transform(rows))
        self.assertEqual(obj.state["feature_names"], restored.state["feature_names"])
        with self.assertRaises(ValueError):
            restored.transform([{"mileage": float("inf")}])
        with self.assertRaises(ValueError):
            Preprocessor().fit([])


class BaselineTests(unittest.TestCase):
    def test_group_median_brand_fallback_and_global_fallback(self):
        rows = ([{"brand": "Toyota", "model": "Vios"}] * 3 +
                [{"brand": "Toyota", "model": "Camry"}] * 2 + [{"brand": "Honda", "model": "Civic"}])
        values = [10, 20, 30, 100, 200, 300]
        model = MedianBaseline(grouped=True, min_group_size=3).fit(rows, values)
        predictions = model.predict([{"brand": "Toyota", "model": "Vios"}, {"brand": "Toyota", "model": "Camry"},
                                     {"brand": "Honda", "model": "Civic"}, {"brand": "Ford"}, {}])
        np.testing.assert_array_equal(predictions, [20, 30, 65, 65, 65])
        np.testing.assert_array_equal(MedianBaseline().fit(rows, values).predict([{}, {}]), [65, 65])
        np.testing.assert_array_equal(MedianBaseline.from_dict(model.to_dict()).predict(rows), model.predict(rows))

    def test_invalid_target_and_unfitted_model(self):
        with self.assertRaises(ValueError):
            MedianBaseline().fit([{}], [float("nan")])
        with self.assertRaises(ValueError):
            MedianBaseline().predict([{}])


class LinearRegressionTests(unittest.TestCase):
    def test_gradient_matches_finite_differences_including_ridge_and_intercept(self):
        X = np.array([[1.0, 2.0], [-2.0, 1.0], [0.5, -3.0]])
        y, w, b, ridge = np.array([3.0, -2.0, 4.0]), np.array([0.2, -0.1]), 0.4, 0.3
        _, gradient, intercept_gradient = loss_and_gradient(X, y, w, b, ridge)
        epsilon = 1e-6
        numeric = []
        for i in range(len(w)):
            shift = np.zeros_like(w)
            shift[i] = epsilon
            numeric.append((loss_and_gradient(X, y, w + shift, b, ridge)[0] -
                            loss_and_gradient(X, y, w - shift, b, ridge)[0]) / (2 * epsilon))
        bias_numeric = (loss_and_gradient(X, y, w, b + epsilon, ridge)[0] -
                        loss_and_gradient(X, y, w, b - epsilon, ridge)[0]) / (2 * epsilon)
        np.testing.assert_allclose(gradient, numeric, atol=1e-8)
        self.assertAlmostEqual(intercept_gradient, bias_numeric, places=8)

    def test_known_solution_matches_lstsq_predictions_on_singular_features(self):
        x = np.linspace(-1, 1, 101)
        X = np.column_stack([x, x, np.ones(len(x))])
        y = 2 * x + 3
        obj = LinearRegression(learning_rate=0.1, tolerance=1e-9).fit(X, y)
        reference = np.column_stack([np.ones(len(X)), X])
        expected = reference @ np.linalg.lstsq(reference, y, rcond=None)[0]
        np.testing.assert_allclose(obj.predict(X), expected, atol=1e-7)
        self.assertLess(obj.loss_history[-1], obj.loss_history[0])
        self.assertTrue(obj.converged)

    def test_constant_targets_and_shape_validation(self):
        model = LinearRegression().fit(np.zeros((5, 2)), np.full(5, 7.0))
        np.testing.assert_array_equal(model.predict(np.zeros((2, 2))), [7, 7])
        with self.assertRaises(ValueError):
            model.predict(np.zeros((1, 3)))
        with self.assertRaises(ValueError):
            LinearRegression().fit([[float("nan")]], [1])
        with self.assertRaises(ValueError):
            LinearRegression(learning_rate=-1)

    def test_serialization_preserves_predictions_for_both_model_types(self):
        X = np.arange(10, dtype=float).reshape(-1, 1) / 10
        models = [(LinearRegression().fit(X, X[:, 0] * 3 + 2), X),
                  (MedianBaseline().fit([{}, {}], [10, 20]), [{}, {}])]
        with tempfile.TemporaryDirectory() as temporary:
            for i, (model, inputs) in enumerate(models):
                path = Path(temporary) / f"model{i}.json"
                save_model(model, path)
                np.testing.assert_array_equal(load_model(path).predict(inputs), model.predict(inputs))


class MetricTests(unittest.TestCase):
    def test_hand_calculated_metrics_and_money_units(self):
        result = regression_metrics([1, 2, 3], [1, 2, 4])
        self.assertAlmostEqual(result["mae_vnd"], 1 / 3)
        self.assertAlmostEqual(result["mse_vnd2"], 1 / 3)
        self.assertAlmostEqual(result["rmse_vnd"], np.sqrt(1 / 3))
        self.assertEqual(result["r2"], 0.5)
        self.assertAlmostEqual(result["mae_million_vnd"], 1 / 3_000_000)

    def test_undefined_r2_invalid_values_and_subgroup_sample_counts(self):
        self.assertIsNone(regression_metrics([1, 1], [1, 2])["r2"])
        self.assertIsNone(regression_metrics([1], [2])["r2"])
        self.assertLess(regression_metrics([1, 2], [10, 20])["r2"], 0)
        for actual, predicted in (([], []), ([1], [1, 2]), ([1], [float("nan")])):
            with self.assertRaises(ValueError):
                regression_metrics(actual, predicted)
        groups = subgroup_metrics([{"brand": "A"}, {"brand": "A"}, {"brand": "B"}], [1, 2, 3], [2, 2, 4], "brand")
        self.assertEqual(groups["A"]["n_samples"], 2)
        self.assertEqual(groups["B"]["n_samples"], 1)
        ages = subgroup_metrics([{"car_age": 0}, {"car_age": None}], [1, 2], [1, 2], "car_age")
        self.assertEqual(set(ages), {"0", "unknown"})
        self.assertEqual(ages["0"]["n_samples"], 1)
