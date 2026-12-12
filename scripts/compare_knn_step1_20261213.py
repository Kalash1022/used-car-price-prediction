"""Compare every integer k=1..100 with the existing Validation split."""

import argparse
from contextlib import redirect_stdout
import io
import json
import math
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from scripts import compare_knn_large_k_20261213 as experiment


experiment.NEW_K = tuple(range(1, 101))
experiment.K_VALUES = tuple(range(1, 101))
experiment.OUTPUT = Path("reports/knn_step1_comparison_20261213")
PRIOR = (Path("reports/knn_k_comparison_20261212/summary.json"),
         Path("reports/knn_more_k_comparison_20261212/summary.json"),
         Path("reports/knn_large_k_comparison_20261213/summary.json"))


def main(usage_id):
    print("Running all k=1..100 on the same Train/Validation split.", flush=True)
    with redirect_stdout(io.StringIO()):
        experiment.main(usage_id)
    path = experiment.OUTPUT / "summary.json"
    summary = json.loads(path.read_text(encoding="utf-8"))
    previous = {}
    for prior_path in PRIOR:
        prior = json.loads(prior_path.read_text(encoding="utf-8"))
        if prior["dataset_id"] != summary["dataset_id"] or prior["split_id"] != summary["split_id"]:
            raise ValueError(f"Previous comparison uses a different dataset or split: {prior_path}")
        for k, result in prior["results"].items():
            if not math.isclose(result["overall"]["mae_vnd"], summary["results"][k]["overall"]["mae_vnd"], rel_tol=1e-12, abs_tol=1e-4):
                raise ValueError(f"Previously saved k={k} MAE differs")
            previous[k] = result["overall"]["mae_vnd"]
    ordered = sorted(range(1, 101), key=lambda k: (summary["results"][str(k)]["overall"]["mae_vnd"], k))
    summary["tested_k_values"] = list(range(1, 101))
    summary["new_k_values"] = [k for k in range(1, 101) if str(k) not in previous]
    summary["best_overall_k_by_validation_mae"] = ordered[0]
    summary["best_new_k_by_validation_mae"] = min(summary["new_k_values"], key=lambda k: (summary["results"][str(k)]["overall"]["mae_vnd"], k))
    summary["top_10_k_by_validation_mae"] = ordered[:10]
    summary["prior_k_values_matched"] = sorted(int(k) for k in previous)
    summary["wrapper_script_sha256"] = sha256_file(Path(__file__))
    write_json(path, summary)
    print(json.dumps({"best_k": ordered[0], "top_10": [{"k": k, **summary["results"][str(k)]["overall"]} for k in ordered[:10]],
                      "prior_k_values_matched": summary["prior_k_values_matched"], "test_evaluated": False}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
