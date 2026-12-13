import json
from pathlib import Path

from car_price_ml.data import write_json
from car_price_ml.models.baseline import MedianBaseline
from car_price_ml.models.linear import LinearRegression, OrdinaryLinearRegression, RidgeRegression
from car_price_ml.models.knn import KNNRegressor
from car_price_ml.models.forest import RandomForestRegressor
from car_price_ml.models.tree import DecisionTreeRegressor


def model_payload(model):
    if isinstance(model, OrdinaryLinearRegression):
        kind = "linear_ordinary"
    elif isinstance(model, RidgeRegression):
        kind = "ridge_regression"
    elif isinstance(model, LinearRegression):
        kind = "linear_regression"
    elif isinstance(model, KNNRegressor):
        kind = "knn"
    elif isinstance(model, MedianBaseline):
        kind = "median_baseline"
    elif isinstance(model, DecisionTreeRegressor):
        kind = "decision_tree"
    elif isinstance(model, RandomForestRegressor):
        kind = "random_forest"
    else:
        raise ValueError("Unsupported model type")
    return {"kind": kind, "state": model.to_dict()}


def model_from_payload(payload):
    if payload["kind"] == "linear_ordinary":
        return OrdinaryLinearRegression.from_dict(payload["state"])
    if payload["kind"] == "ridge_regression":
        return RidgeRegression.from_dict(payload["state"])
    if payload["kind"] == "linear_regression":
        return LinearRegression.from_dict(payload["state"])
    if payload["kind"] == "knn":
        return KNNRegressor.from_dict(payload["state"])
    if payload["kind"] == "median_baseline":
        return MedianBaseline.from_dict(payload["state"])
    if payload["kind"] == "decision_tree":
        return DecisionTreeRegressor.from_dict(payload["state"])
    if payload["kind"] == "random_forest":
        return RandomForestRegressor.from_dict(payload["state"])
    raise ValueError("Unsupported model kind")


def save_model(model, path):
    write_json(path, model_payload(model))


def load_model(path):
    return model_from_payload(json.loads(Path(path).read_text(encoding="utf-8")))
