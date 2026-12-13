"""Run additional fixed Decision Tree configurations on the guarded split."""

import argparse
import json
from pathlib import Path

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file
from scripts import compare_tree_forest_configs_20261213 as comparison

EXTRA = {
    "tree_d49_leaf2_gain100": {"kind": "decision_tree", "max_depth": 49, "min_samples_leaf": 2,
                                "min_impurity_decrease": 100.0, "max_features": None, "seed": 42},
    "tree_d49_leaf3_gain25": {"kind": "decision_tree", "max_depth": 49, "min_samples_leaf": 3,
                               "min_impurity_decrease": 25.0, "max_features": None, "seed": 42},
    "tree_d32_leaf2_gain25": {"kind": "decision_tree", "max_depth": 32, "min_samples_leaf": 2,
                               "min_impurity_decrease": 25.0, "max_features": None, "seed": 42},
}


def main(name, usage_id, resume=False):
    comparison.CONFIGS.update(EXTRA)
    comparison.main(name, usage_id, resume)
    path = Path("reports/tree_forest_configs_20261213") / name / "summary.json"
    summary = json.loads(path.read_text(encoding="utf-8"))
    summary["wrapper_script_sha256"] = sha256_file(Path(__file__))
    atomic_json(path, summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, choices=tuple(EXTRA))
    parser.add_argument("--usage-id", required=True)
    parser.add_argument("--resume", action="store_true")
    options = parser.parse_args()
    main(options.config, options.usage_id, options.resume)
