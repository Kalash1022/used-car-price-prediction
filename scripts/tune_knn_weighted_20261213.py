"""Compare weighted KNN settings on protected Train/Validation, without Test."""

import argparse
import csv
from pathlib import Path
import time
import traceback

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage

SOURCE_RUN = "20261211T154918_44c9e632"
OUTPUT = Path("reports/knn_weighted_20261213")
REFERENCE = Path("reports/knn_step1_comparison_20261213/validation_predictions.csv")


def main(usage_id):
    OUTPUT.mkdir(parents=True, exist_ok=False)
    status = {"status": "preflight", "validation_completed": 0}
    write_json(OUTPUT / "progress.json", status)
    try:
        metadata, bundle, split = load_run(SOURCE_RUN)
        folder = Path("data/ml") / metadata["dataset_id"]
        dataset = verify_dataset(folder)
        if dataset["fingerprint"] != metadata["dataset_fingerprint"]:
            raise ValueError("Dataset fingerprint mismatch")
        parts = partition_rows(read_rows(folder / "observations.csv"), split)
        train, val = parts["train"], parts["validation"]
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata["dataset_id"], "development")["blocked_groups"])
        if protected & {row["group_id"] for row in train + val}:
            raise ValueError("Protected group in development")
        if not {row["group_id"] for row in parts["test"]}.issubset(protected):
            raise ValueError("Source Test not fully protected")
        state = bundle["preprocessing"]
        prep = Preprocessor(state["min_category_count"], state.get("input_policy")).fit(train)
        if prep.to_dict() != state:
            raise ValueError("Preprocessing differs from source Train-only state")
        X, Xval = prep.transform(train), prep.transform(val)
        y, actual = targets(train), targets(val)
        norms = np.einsum("ij,ij->i", X, X)
        estimates = {f"power{power}_k{k}": np.empty(len(val)) for power in (1, 2) for k in range(1, 21)}
        uniform2 = np.empty(len(val))
        started = time.perf_counter()
        status.update(status="running", train_samples=len(train), validation_samples=len(val))
        write_json(OUTPUT / "progress.json", status)
        print(f"Preflight OK; comparing 40 weighted KNN configurations on {len(val)} Validation rows", flush=True)
        for start in range(0, len(val), 32):
            query = Xval[start:start + 32]
            distances = np.einsum("ij,ij->i", query, query)[:, None] + norms[None, :] - 2.0 * (query @ X.T)
            if not np.isfinite(distances).all():
                raise ValueError("Nonfinite KNN distances")
            np.maximum(distances, 0.0, out=distances)
            for offset, distance in enumerate(distances):
                threshold = np.partition(distance, 19)[19]
                closer = np.flatnonzero(distance < threshold)
                tied = np.flatnonzero(distance == threshold)[:20 - len(closer)]
                selected = np.concatenate((closer, tied))
                ordered = selected[np.lexsort((selected, distance[selected]))]
                chosen_d = np.sqrt(distance[ordered])
                chosen_y = y[ordered]
                uniform2[start + offset] = float(chosen_y[:2].mean())
                for k in range(1, 21):
                    d, prices = chosen_d[:k], chosen_y[:k]
                    zero = d == 0
                    if zero.any():
                        value = float(prices[zero].mean())
                        for power in (1, 2):
                            estimates[f"power{power}_k{k}"][start + offset] = value
                    else:
                        # Rescale inverse distances by the nearest to avoid overflow.
                        ratio = d[0] / d
                        for power in (1, 2):
                            weights = ratio ** power
                            estimates[f"power{power}_k{k}"][start + offset] = float(weights @ prices / weights.sum())
            if (start // 32) % 20 == 0 or start + 32 >= len(val):
                status.update(validation_completed=min(start + 32, len(val)), elapsed_seconds=time.perf_counter() - started)
                write_json(OUTPUT / "progress.json", status)
        reference = {row["observation_id"]: row for row in read_rows(REFERENCE)}
        if set(reference) != {row["observation_id"] for row in val}:
            raise ValueError("Reference Validation identifiers differ")
        expected = np.asarray([float(reference[row["observation_id"]]["knn_k2"]) for row in val])
        if not np.allclose(expected, uniform2, rtol=1e-12, atol=1e-5):
            raise ValueError("Uniform k=2 differs from reference")
        scores = {name: regression_metrics(actual, estimate) for name, estimate in estimates.items()}
        scores["uniform_k2_reference"] = regression_metrics(actual, uniform2)
        best = min(estimates, key=lambda name: (scores[name]["mae_vnd"], name))
        with (OUTPUT / "validation_predictions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["observation_id", "actual_vnd", *estimates])
            for i, row in enumerate(val):
                writer.writerow([row["observation_id"], float(actual[i]), *(float(value[i]) for value in estimates.values())])
        summary = {"source_run": SOURCE_RUN, "dataset_id": metadata["dataset_id"],
                   "dataset_fingerprint": dataset["fingerprint"], "split_id": split["split_id"], "usage_id": usage_id,
                   "train_samples": len(train), "validation_samples": len(val), "test_scored": False,
                   "method": "Exact Euclidean KNN, inverse distance powers 1 and 2, k=1..20; zero distances averaged",
                   "best_by_validation_mae": best, "scores": scores,
                   "caveat": "Experimental weighting is not integrated into KNN predict CLI; Validation has been reused.",
                   "source_sha256": source_hash(), "script_sha256": sha256_file(Path(__file__))}
        write_json(OUTPUT / "summary.json", summary)
        status.update(status="complete", best=best)
        write_json(OUTPUT / "progress.json", status)
        print(f"Complete; best={best}, MAE={scores[best]['mae_million_vnd']:.3f} million VND", flush=True)
    except Exception as exc:
        status.update(status="failed", error=str(exc), traceback=traceback.format_exc())
        write_json(OUTPUT / "progress.json", status)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usage-id", required=True)
    main(parser.parse_args().usage_id)
