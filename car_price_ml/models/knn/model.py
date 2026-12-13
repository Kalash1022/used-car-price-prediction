"""Exact K-nearest-neighbor regression using Euclidean distance and NumPy."""

import numpy as np


class KNNRegressor:
    def __init__(self, n_neighbors=5, weights="uniform"):
        if not isinstance(n_neighbors, int) or isinstance(n_neighbors, bool) or n_neighbors < 1:
            raise ValueError("n_neighbors must be a positive integer")
        if weights not in ("uniform", "distance", "distance_squared"):
            raise ValueError("weights must be uniform, distance or distance_squared")
        self.params = {"n_neighbors": n_neighbors, "weights": weights}
        self.X_train = None
        self.y_train = None

    def fit(self, X, y):
        X = np.asarray(X, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        if X.ndim != 2 or not len(X) or not X.shape[1] or y.ndim != 1 or len(y) != len(X):
            raise ValueError("X must be a nonempty matrix and y a matching vector")
        if not np.isfinite(X).all() or not np.isfinite(y).all():
            raise ValueError("KNN training inputs must be finite")
        if self.params["n_neighbors"] > len(X):
            raise ValueError("n_neighbors cannot exceed the number of training samples")
        # Own copies so later mutations to the caller's matrix cannot alter the model.
        self.X_train = np.array(X, dtype=np.float64, order="C", copy=True)
        self.y_train = y.copy()
        return self

    def predict(self, X):
        if self.X_train is None:
            raise ValueError("KNN is not fitted")
        X = np.asarray(X, dtype=np.float64)
        if X.ndim != 2 or X.shape[1] != self.X_train.shape[1] or not np.isfinite(X).all():
            raise ValueError("Prediction matrix must be finite with the fitted feature count")
        result = np.empty(len(X), dtype=np.float64)
        train_norm = np.einsum("ij,ij->i", self.X_train, self.X_train)
        k = self.params["n_neighbors"]
        # Bound the temporary distance matrix; never allocate n_query * n_train at once.
        for start in range(0, len(X), 32):
            query = X[start:start + 32]
            distances = np.einsum("ij,ij->i", query, query)[:, None] + train_norm[None, :]
            distances -= 2.0 * (query @ self.X_train.T)
            if not np.isfinite(distances).all():
                raise ValueError("KNN distance overflow; check feature scaling")
            np.maximum(distances, 0.0, out=distances)
            for offset, distance in enumerate(distances):
                # Resolve equal distances by original training-row order, including at the k boundary.
                threshold = np.partition(distance, k - 1)[k - 1]
                closer = np.flatnonzero(distance < threshold)
                tied = np.flatnonzero(distance == threshold)[:k - len(closer)]
                neighbors = np.concatenate((closer, tied))
                prices = self.y_train[neighbors]
                if self.params["weights"] == "uniform":
                    result[start + offset] = prices.mean()
                else:
                    selected_distances = np.sqrt(distance[neighbors])
                    zero = selected_distances == 0
                    if np.any(zero):
                        result[start + offset] = prices[zero].mean()
                    else:
                        # Rescale by the nearest distance to keep weights bounded.
                        weights = selected_distances.min() / selected_distances
                        if self.params["weights"] == "distance_squared":
                            weights = weights ** 2
                        result[start + offset] = weights @ prices / weights.sum()
        return result

    def to_dict(self):
        if self.X_train is None:
            raise ValueError("KNN is not fitted")
        return {"schema_version": 1, "params": self.params.copy(),
                "X_train": self.X_train.tolist(), "y_train": self.y_train.tolist()}

    @classmethod
    def from_dict(cls, state):
        if state.get("schema_version") != 1:
            raise ValueError("Unsupported KNN schema")
        return cls(**state["params"]).fit(state["X_train"], state["y_train"])
