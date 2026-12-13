"""Random forest regression with bootstrap rows and random node features."""

import numpy as np

from car_price_ml.models.tree import DecisionTreeRegressor, checked_matrix, feature_count


class RandomForestRegressor:
    def __init__(self, n_estimators=100, max_depth=10, min_samples_split=2,
                 min_samples_leaf=2, max_features="sqrt", seed=42, min_impurity_decrease=0.0):
        if not isinstance(n_estimators, int) or isinstance(n_estimators, bool) or n_estimators < 1:
            raise ValueError("n_estimators must be a positive integer")
        DecisionTreeRegressor(max_depth, min_samples_split, min_samples_leaf, max_features, seed, min_impurity_decrease)
        self.params = {"n_estimators": n_estimators, "max_depth": max_depth,
                       "min_samples_split": min_samples_split, "min_samples_leaf": min_samples_leaf,
                       "max_features": max_features, "seed": seed,
                       "min_impurity_decrease": float(min_impurity_decrease)}
        self.trees = []

    def fit(self, X, y):
        X, y = checked_matrix(X, y)
        self.n_features = X.shape[1]
        feature_count(self.params["max_features"], self.n_features)
        rng = np.random.default_rng(self.params["seed"])
        trees = []
        for _ in range(self.params["n_estimators"]):
            indices = rng.integers(0, len(X), size=len(X))
            tree_seed = int(rng.integers(0, np.iinfo(np.int32).max))
            tree = DecisionTreeRegressor(**{key: value for key, value in self.params.items()
                                            if key not in ("n_estimators", "seed")}, seed=tree_seed)
            trees.append(tree.fit(X[indices], y[indices]))
        self.trees = trees
        return self

    def predict(self, X):
        if not self.trees:
            raise ValueError("Forest is not fitted")
        # Accumulate predictions rather than keeping a matrix of all tree outputs.
        total = None
        for tree in self.trees:
            values = tree.predict(X)
            total = values if total is None else total + values
        return total / len(self.trees)

    def to_dict(self):
        if not self.trees:
            raise ValueError("Forest is not fitted")
        return {"schema_version": 1, "params": self.params.copy(), "n_features": self.n_features,
                "trees": [tree.to_dict() for tree in self.trees]}

    @classmethod
    def from_dict(cls, state):
        if state.get("schema_version") != 1:
            raise ValueError("Unsupported forest schema")
        obj = cls(**state["params"])
        obj.n_features = int(state["n_features"])
        obj.trees = [DecisionTreeRegressor.from_dict(tree) for tree in state["trees"]]
        if len(obj.trees) != obj.params["n_estimators"] or any(tree.n_features != obj.n_features for tree in obj.trees):
            raise ValueError("Invalid forest artifact")
        return obj
