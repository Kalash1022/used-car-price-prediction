"""Linear regression learned by batch gradient descent, with an intercept."""

import math

import numpy as np


def loss_and_gradient(X, y, weights, intercept, ridge=0.0):
    error = X @ weights + intercept - y
    loss = float(np.mean(error ** 2) + ridge * (weights @ weights))
    return loss, 2 * (X.T @ error) / len(y) + 2 * ridge * weights, float(2 * error.mean())


class LinearRegression:
    def __init__(self, learning_rate=0.03, max_iterations=10000, tolerance=1e-6, ridge=0.0):
        if not math.isfinite(learning_rate) or learning_rate <= 0:
            raise ValueError("learning_rate must be positive and finite")
        if not isinstance(max_iterations, int) or isinstance(max_iterations, bool) or max_iterations < 1:
            raise ValueError("max_iterations must be a positive integer")
        if not math.isfinite(tolerance) or tolerance <= 0 or not math.isfinite(ridge) or ridge < 0:
            raise ValueError("tolerance must be positive; ridge must be nonnegative; both must be finite")
        self.params = {"learning_rate": learning_rate, "max_iterations": max_iterations,
                       "tolerance": tolerance, "ridge": ridge}
        self.weights = None

    def fit(self, X, y):
        X, y = np.asarray(X, dtype=np.float64), np.asarray(y, dtype=np.float64)
        if X.ndim != 2 or y.ndim != 1 or len(X) != len(y) or not len(y):
            raise ValueError("X must be a nonempty matrix and y a matching vector")
        if not np.isfinite(X).all() or not np.isfinite(y).all():
            raise ValueError("Training inputs must be finite")
        offset = float(y.mean())
        centered = y - offset
        weights, intercept = np.zeros(X.shape[1], dtype=np.float64), 0.0
        history, converged, updates = [], False, 0
        for _ in range(self.params["max_iterations"]):
            loss, gradient, bias_gradient = loss_and_gradient(X, centered, weights, intercept, self.params["ridge"])
            if not math.isfinite(loss) or not np.isfinite(gradient).all() or not math.isfinite(bias_gradient):
                raise ValueError("Gradient descent diverged; check scaling or reduce learning_rate")
            history.append(loss)
            if math.sqrt(float(gradient @ gradient) + bias_gradient ** 2) <= self.params["tolerance"]:
                converged = True
                break
            weights -= self.params["learning_rate"] * gradient
            intercept -= self.params["learning_rate"] * bias_gradient
            updates += 1
        final_loss, _, _ = loss_and_gradient(X, centered, weights, intercept, self.params["ridge"])
        if not math.isfinite(final_loss):
            raise ValueError("Gradient descent produced a nonfinite model")
        if not history or final_loss != history[-1]:
            history.append(final_loss)
        self.weights, self.intercept = weights, intercept + offset
        self.loss_history, self.converged, self.n_iterations = history, converged, updates
        return self

    def predict(self, X):
        if self.weights is None:
            raise ValueError("Linear regression is not fitted")
        X = np.asarray(X, dtype=np.float64)
        if X.ndim != 2 or X.shape[1] != len(self.weights) or not np.isfinite(X).all():
            raise ValueError("Prediction matrix must be finite with the fitted feature count")
        result = X @ self.weights + self.intercept
        if not np.isfinite(result).all():
            raise ValueError("Model produced nonfinite predictions")
        return result

    def to_dict(self):
        if self.weights is None:
            raise ValueError("Linear regression is not fitted")
        return {"schema_version": 1, "params": self.params.copy(), "weights": self.weights.tolist(),
                "intercept": self.intercept, "loss_history": self.loss_history.copy(),
                "converged": self.converged, "n_iterations": self.n_iterations}

    @classmethod
    def from_dict(cls, state):
        if state.get("schema_version") != 1:
            raise ValueError("Unsupported linear-regression schema")
        obj = cls(**state["params"])
        obj.weights = np.asarray(state["weights"], dtype=np.float64)
        obj.intercept = float(state["intercept"])
        if obj.weights.ndim != 1 or not np.isfinite(obj.weights).all() or not math.isfinite(obj.intercept):
            raise ValueError("Invalid linear-regression artifact")
        obj.loss_history = list(state["loss_history"])
        obj.converged, obj.n_iterations = bool(state["converged"]), int(state["n_iterations"])
        return obj
