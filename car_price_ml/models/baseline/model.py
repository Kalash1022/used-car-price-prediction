from collections import defaultdict
import json

import numpy as np

from car_price_ml.preprocessing import category


def group_key(row):
    return json.dumps([category(row.get("brand")), category(row.get("model"))], ensure_ascii=False)


class MedianBaseline:
    def __init__(self, grouped=False, min_group_size=20):
        if not isinstance(min_group_size, int) or min_group_size < 1:
            raise ValueError("min_group_size must be a positive integer")
        self.grouped = grouped
        self.min_group_size = min_group_size
        self.state = None

    def fit(self, rows, y):
        y = np.asarray(y, dtype=np.float64)
        if y.ndim != 1 or len(y) != len(rows) or not len(y) or not np.isfinite(y).all():
            raise ValueError("Finite targets must match nonempty training rows")
        brands, groups = defaultdict(list), defaultdict(list)
        for row, price in zip(rows, y):
            brands[category(row.get("brand"))].append(float(price))
            if category(row.get("brand")) is not None and category(row.get("model")) is not None:
                groups[group_key(row)].append(float(price))
        self.state = {"schema_version": 1, "grouped": self.grouped, "min_group_size": self.min_group_size,
                      "global_median": float(np.median(y)),
                      "brands": {key: float(np.median(values)) for key, values in brands.items()
                                 if key is not None and len(values) >= self.min_group_size},
                      "groups": {key: float(np.median(values)) for key, values in groups.items()
                                 if len(values) >= self.min_group_size}}
        return self

    def predict(self, rows):
        if self.state is None:
            raise ValueError("Baseline is not fitted")
        if not self.grouped:
            return np.full(len(rows), self.state["global_median"], dtype=np.float64)
        return np.array([self.state["groups"].get(group_key(row), self.state["brands"].get(
            category(row.get("brand")), self.state["global_median"])) for row in rows], dtype=np.float64)

    def to_dict(self):
        if self.state is None:
            raise ValueError("Baseline is not fitted")
        import copy
        return copy.deepcopy(self.state)

    @classmethod
    def from_dict(cls, state):
        if state.get("schema_version") != 1:
            raise ValueError("Unsupported baseline schema")
        obj = cls(state["grouped"], state["min_group_size"])
        import copy
        obj.state = copy.deepcopy(state)
        return obj
