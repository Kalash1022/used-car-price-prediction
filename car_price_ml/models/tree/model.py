"""CART regression using exact squared-error splits and NumPy arrays."""

import math

import numpy as np


def checked_matrix(X, y=None):
    X = np.asarray(X, dtype=np.float64)
    if X.ndim != 2 or not len(X) or not X.shape[1] or not np.isfinite(X).all():
        raise ValueError("X must be a nonempty finite matrix with at least one feature")
    if y is None:
        return X
    y = np.asarray(y, dtype=np.float64)
    if y.ndim != 1 or len(y) != len(X) or not np.isfinite(y).all():
        raise ValueError("y must be a finite vector matching X")
    return X, y


def feature_count(max_features, n_features):
    if max_features is None:
        return n_features
    if max_features == "sqrt":
        return max(1, math.isqrt(n_features))
    if isinstance(max_features, int) and not isinstance(max_features, bool) and 1 <= max_features <= n_features:
        return max_features
    if isinstance(max_features, float) and math.isfinite(max_features) and 0 < max_features <= 1:
        return max(1, int(max_features * n_features))
    raise ValueError("max_features must be None, 'sqrt', a valid integer, or a fraction in (0, 1]")


class DecisionTreeRegressor:
    def __init__(self, max_depth=8, min_samples_split=2, min_samples_leaf=2,
                 max_features=None, seed=42, min_impurity_decrease=0.0):
        if max_depth is not None and (not isinstance(max_depth, int) or isinstance(max_depth, bool) or max_depth < 0):
            raise ValueError("max_depth must be a nonnegative integer or None")
        for name, value, minimum in (("min_samples_split", min_samples_split, 2), ("min_samples_leaf", min_samples_leaf, 1)):
            if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")
        if isinstance(min_impurity_decrease, bool) or not isinstance(min_impurity_decrease, (int, float)) or not math.isfinite(min_impurity_decrease) or min_impurity_decrease < 0:
            raise ValueError("min_impurity_decrease must be finite and nonnegative")
        self.params = {"max_depth": max_depth, "min_samples_split": min_samples_split,
                       "min_samples_leaf": min_samples_leaf, "max_features": max_features, "seed": seed,
                       "min_impurity_decrease": float(min_impurity_decrease)}
        self.root = None

    def fit(self, X, y):
        X, y = checked_matrix(X, y)
        self.n_features = X.shape[1]
        candidates = feature_count(self.params["max_features"], self.n_features)
        rng = np.random.default_rng(self.params["seed"])

        def build(indices, depth):
            values = y[indices]
            mean = float(values.mean())
            node = {"value": mean, "n_samples": len(indices)}
            if (len(indices) < max(self.params["min_samples_split"], 2 * self.params["min_samples_leaf"])
                    or (self.params["max_depth"] is not None and depth >= self.params["max_depth"])
                    or np.all(values == values[0])):
                return node
            # Center targets locally to avoid cancellation in prefix sums for large prices.
            centered = values - mean
            parent_error = float(centered @ centered)
            best_error, best = parent_error, None
            features = np.arange(self.n_features) if candidates == self.n_features else np.sort(
                rng.choice(self.n_features, candidates, replace=False))
            for feature in features:
                order = np.argsort(X[indices, feature], kind="stable")
                sorted_x = X[indices[order], feature]
                sorted_y = centered[order]
                count = np.arange(1, len(indices))
                valid = (sorted_x[:-1] < sorted_x[1:]) & (count >= self.params["min_samples_leaf"]) & (
                    len(indices) - count >= self.params["min_samples_leaf"])
                if not np.any(valid):
                    continue
                cumulative, squares = np.cumsum(sorted_y), np.cumsum(sorted_y ** 2)
                left_sum, right_sum = cumulative[:-1], cumulative[-1] - cumulative[:-1]
                errors = (squares[:-1] - left_sum ** 2 / count + squares[-1] - squares[:-1]
                          - right_sum ** 2 / (len(indices) - count))
                errors = np.maximum(errors, 0)
                position = int(np.argmin(np.where(valid, errors, np.inf)))
                error = float(errors[position])
                if error < best_error - 1e-12 * max(1.0, parent_error):
                    low, high = float(sorted_x[position]), float(sorted_x[position + 1])
                    threshold = low / 2 + high / 2
                    if not low <= threshold < high:
                        threshold = low
                    best_error = error
                    best = (int(feature), threshold, indices[order[:position + 1]], indices[order[position + 1:]])
            if best is not None and (parent_error - best_error) / len(indices) >= self.params["min_impurity_decrease"]:
                feature, threshold, left, right = best
                node.update(feature=feature, threshold=threshold, gain=parent_error - best_error,
                            left=build(left, depth + 1), right=build(right, depth + 1))
            return node

        self.root = build(np.arange(len(y)), 0)
        return self

    def predict(self, X):
        if self.root is None:
            raise ValueError("Tree is not fitted")
        X = np.asarray(X, dtype=np.float64)
        if X.ndim != 2 or X.shape[1] != self.n_features or not np.isfinite(X).all():
            raise ValueError("Prediction matrix must be finite with the fitted feature count")
        estimates = []
        for row in X:
            node = self.root
            while "feature" in node:
                node = node["left"] if row[node["feature"]] <= node["threshold"] else node["right"]
            estimates.append(node["value"])
        return np.asarray(estimates, dtype=np.float64)

    def to_dict(self):
        if self.root is None:
            raise ValueError("Tree is not fitted")
        import copy
        return {"schema_version": 1, "params": self.params.copy(), "n_features": self.n_features,
                "root": copy.deepcopy(self.root)}

    @classmethod
    def from_dict(cls, state):
        if state.get("schema_version") != 1:
            raise ValueError("Unsupported tree schema")
        import copy
        obj = cls(**state["params"])
        obj.n_features, obj.root = int(state["n_features"]), copy.deepcopy(state["root"])
        if obj.n_features < 1 or not isinstance(obj.root, dict):
            raise ValueError("Invalid tree artifact")
        return obj
