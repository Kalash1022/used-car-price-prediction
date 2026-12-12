import json
from pathlib import Path
import tempfile
import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("Install requirements-ml.txt to run tree tests") from exc

from car_price_ml.models.serialization import load_model, save_model
from car_price_ml.models.tree import DecisionTreeRegressor, feature_count


class TreeTests(unittest.TestCase):
    def test_known_best_split_and_leaf_means(self):
        X, y = np.arange(4).reshape(-1, 1), np.array([0, 0, 10, 10])
        tree = DecisionTreeRegressor(max_depth=1, min_samples_leaf=1).fit(X, y)
        self.assertEqual(tree.root["feature"], 0)
        self.assertEqual(tree.root["threshold"], 1.5)
        self.assertEqual(tree.root["gain"], 100)
        np.testing.assert_array_equal(tree.predict(X), y)

    def test_duplicate_features_are_not_split_at_equal_values(self):
        X = [[0], [0], [1], [1]]
        tree = DecisionTreeRegressor(max_depth=1).fit(X, [0, 4, 6, 10])
        self.assertEqual(tree.root["threshold"], 0.5)
        np.testing.assert_array_equal(tree.predict(X), [2, 2, 8, 8])
        for child in ("left", "right"):
            self.assertEqual(tree.root[child]["n_samples"], 2)

    def test_root_split_matches_brute_force_squared_error(self):
        rng = np.random.default_rng(11)
        for _ in range(20):
            X, y = rng.integers(0, 5, (12, 3)), rng.normal(size=12)
            best = np.sum((y - y.mean()) ** 2)
            for feature in range(3):
                unique = np.unique(X[:, feature])
                for low, high in zip(unique[:-1], unique[1:]):
                    left = X[:, feature] <= (low + high) / 2
                    if min(left.sum(), (~left).sum()) >= 2:
                        error = np.sum((y[left] - y[left].mean()) ** 2) + np.sum((y[~left] - y[~left].mean()) ** 2)
                        best = min(best, error)
            tree = DecisionTreeRegressor(max_depth=1).fit(X, y)
            self.assertAlmostEqual(float(np.sum((tree.predict(X) - y) ** 2)), float(best), places=10)

    def test_depth_leaf_and_constant_stopping_rules(self):
        X, y = np.arange(8).reshape(-1, 1), np.arange(8)
        for params in ({"max_depth": 0}, {"min_samples_leaf": 5}, {"min_samples_split": 9}):
            obj = DecisionTreeRegressor(**params).fit(X, y)
            self.assertNotIn("feature", obj.root)
            np.testing.assert_array_equal(obj.predict(X), np.full(8, 3.5))
        self.assertNotIn("feature", DecisionTreeRegressor().fit(X, np.ones(8)).root)
        self.assertNotIn("feature", DecisionTreeRegressor().fit(np.ones((8, 2)), y).root)

    def test_random_features_seed_and_shape_checks(self):
        rng = np.random.default_rng(9)
        X = rng.normal(size=(40, 8))
        y = X[:, 0] + X[:, 1] ** 2
        first = DecisionTreeRegressor(max_features="sqrt", seed=42).fit(X, y)
        self.assertEqual(first.to_dict(), DecisionTreeRegressor(max_features="sqrt", seed=42).fit(X, y).to_dict())
        self.assertNotEqual(first.to_dict(), DecisionTreeRegressor(max_features="sqrt", seed=12).fit(X, y).to_dict())
        self.assertEqual(feature_count("sqrt", 8), 2)
        self.assertEqual(feature_count(0.5, 8), 4)
        for params in ({"max_depth": -1}, {"min_samples_leaf": 0}, {"min_samples_split": 1}):
            with self.assertRaises(ValueError):
                DecisionTreeRegressor(**params)
        for X_bad, y_bad in (([], []), ([[float("nan")]], [1]), ([[1]], [1, 2])):
            with self.assertRaises(ValueError):
                DecisionTreeRegressor().fit(X_bad, y_bad)
        with self.assertRaises(ValueError):
            DecisionTreeRegressor(max_features=9).fit(X, y)
        with self.assertRaises(ValueError):
            first.predict([[1]])


class SerializationTests(unittest.TestCase):
    def setUp(self):
        self.X = np.arange(90, dtype=float).reshape(30, 3)
        self.y = self.X[:, 0] ** 2

    def test_tree_save_load_preserve_predictions(self):
        with tempfile.TemporaryDirectory() as temporary:
            for i, obj in enumerate((DecisionTreeRegressor().fit(self.X, self.y),)):
                state = json.loads(json.dumps(obj.to_dict()))
                restored = type(obj).from_dict(state)
                np.testing.assert_array_equal(obj.predict(self.X), restored.predict(self.X))
                path = Path(temporary) / f"model{i}.json"
                save_model(obj, path)
                np.testing.assert_array_equal(load_model(path).predict(self.X), obj.predict(self.X))
