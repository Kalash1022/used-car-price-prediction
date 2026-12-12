"""Compare k=2,4,6,8,9 with k=5 as a reference on the same development split."""

import argparse
import json
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from scripts import compare_knn_k_20261212 as experiment


experiment.OUTPUT = Path("reports/knn_more_k_comparison_20261212")
experiment.K_VALUES = (2, 4, 5, 6, 8, 9)


def main(usage_id):
    experiment.main(usage_id)
    summary_path = experiment.OUTPUT / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary["wrapper_script_sha256"] = sha256_file(Path(__file__))
    summary["reference_k"] = 5
    write_json(summary_path, summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
