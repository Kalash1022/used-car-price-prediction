"""Grouped development-only CV, anchored to an existing immutable holdout split."""

from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import platform
import tempfile
import time
import uuid

import numpy as np

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.data import SAFE_ID, fingerprint, git_commit, sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics, subgroup_metrics
from car_price_ml.models.baseline import MedianBaseline
from car_price_ml.models.linear import LinearRegression, OrdinaryLinearRegression, RidgeRegression
from car_price_ml.models.knn import KNNRegressor
from car_price_ml.models.forest import RandomForestRegressor
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import group_kfold, partition_rows, validate_folds
from car_price_ml.training import MATRIX_MODELS, MODEL_NAMES, load_run, source_hash, targets, unknown_categories


DEFAULT_CANDIDATES = [
    {"name": "global_median", "model": "global_median"},
    {"name": "grouped_median", "model": "grouped_median", "params": {"min_group_size": 20}},
    {"name": "linear_ridge_0", "model": "linear_regression", "params": {"ridge": 0.0}},
    {"name": "linear_ridge_0p01", "model": "ridge_regression", "params": {"ridge": 0.01}},
    {"name": "tree_depth_6_leaf_5", "model": "decision_tree", "params": {"max_depth": 6, "min_samples_leaf": 5}},
    {"name": "tree_depth_8_leaf_2", "model": "decision_tree", "params": {"max_depth": 8, "min_samples_leaf": 2}},
]


def make_model(name, params, seed):
    params = dict(params)
    if name == "global_median":
        if params:
            raise ValueError("global_median has no configurable parameters")
        return MedianBaseline()
    if name == "grouped_median":
        if set(params) - {"min_group_size"}:
            raise ValueError("grouped_median only accepts min_group_size")
        return MedianBaseline(grouped=True, **params)
    if "seed" in params:
        raise ValueError("Use the CV seed rather than a seed in candidate parameters")
    if name == "linear_regression":
        # Historical CV configs used this name for both zero and nonzero Ridge.
        return LinearRegression(**params) if params.get("ridge", 0.0) != 0 else OrdinaryLinearRegression(**params)
    if name == "ridge_regression":
        return RidgeRegression(**params)
    if name == "knn":
        return KNNRegressor(**params)
    if name == "decision_tree":
        return DecisionTreeRegressor(**params, seed=seed)
    if name == "random_forest":
        return RandomForestRegressor(**params, seed=seed)
    raise ValueError("Unsupported candidate model")


def normalize_candidates(config=None):
    config = {"schema_version": 1, "candidates": DEFAULT_CANDIDATES} if config is None else config
    if not isinstance(config, dict) or config.get("schema_version") != 1 or set(config) != {"schema_version", "candidates"}:
        raise ValueError("CV config requires schema_version=1 and candidates")
    if not isinstance(config["candidates"], list) or not config["candidates"]:
        raise ValueError("CV needs at least one candidate")
    result, names = [], set()
    for candidate in config["candidates"]:
        if not isinstance(candidate, dict) or set(candidate) - {"name", "model", "params", "preprocessing"}:
            raise ValueError("Invalid CV candidate fields")
        name, kind = candidate.get("name"), candidate.get("model")
        if not isinstance(name, str) or not SAFE_ID.fullmatch(name) or len(name) > 80 or name in names:
            raise ValueError("Candidate names must be unique safe IDs of at most 80 characters")
        if kind not in MODEL_NAMES or not isinstance(candidate.get("params", {}), dict):
            raise ValueError("Invalid candidate model or parameters")
        preprocessing = candidate.get("preprocessing", {"min_category_count": 5})
        if not isinstance(preprocessing, dict) or set(preprocessing) != {"min_category_count"}:
            raise ValueError("Candidate preprocessing requires min_category_count")
        count = preprocessing["min_category_count"]
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            raise ValueError("min_category_count must be a positive integer")
        try:
            model = make_model(kind, candidate.get("params", {}), 42)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid candidate {name}: {exc}") from exc
        params = model.params.copy() if kind in MATRIX_MODELS else (
            {"min_group_size": model.min_group_size} if kind == "grouped_median" else {})
        params.pop("seed", None)
        result.append({"name": name, "model": kind, "params": params, "preprocessing": {"min_category_count": count}})
        names.add(name)
    return result


def fit_candidate(candidate, rows, seed, input_policy=None):
    from car_price_ml.feature_policy_20261211 import apply_rows
    preprocessing = Preprocessor(**candidate["preprocessing"], input_policy=input_policy)
    matrix = preprocessing.fit_transform(rows)
    model = make_model(candidate["model"], candidate["params"], seed)
    price = targets(rows)
    if candidate["model"] in MATRIX_MODELS:
        model.fit(matrix, price / 1_000_000)
    else:
        model.fit(apply_rows(rows, input_policy), price)
    return {"schema_version": 1, "candidate": candidate, "seed": seed, "target_scale_vnd": 1_000_000,
            "preprocessing": preprocessing.to_dict(), "model": model_payload(model)}


def candidate_predictions(bundle, rows):
    model = model_from_payload(bundle["model"])
    if bundle["candidate"]["model"] in MATRIX_MODELS:
        matrix = Preprocessor.from_dict(bundle["preprocessing"]).transform(rows)
        return model.predict(matrix) * bundle["target_scale_vnd"]
    from car_price_ml.feature_policy_20261211 import apply_rows
    return model.predict(apply_rows(rows, bundle["preprocessing"].get("input_policy")))


def fold_summary(scores):
    result = {}
    for key in ("mae_vnd", "rmse_vnd", "r2"):
        values = [score[key] for score in scores if score[key] is not None]
        result[key] = {"mean": float(np.mean(values)) if values else None,
                       "std": float(np.std(values)) if values else None, "defined_folds": len(values)}
    return result


def cross_validate(run_id, data_dir=Path("data"), output_dir=Path("."), n_splits=5, seed=42, config=None):
    if not isinstance(seed, int) or isinstance(seed, bool) or not 0 <= seed < 2 ** 32:
        raise ValueError("CV seed must be an integer in [0, 2**32)")
    candidates = normalize_candidates(config)
    data_dir, output_dir = Path(data_dir).resolve(), Path(output_dir).resolve()
    origin, origin_bundle, split = load_run(run_id, output_dir)
    input_policy = origin_bundle["preprocessing"].get("input_policy")
    dataset_dir = data_dir / "ml" / origin["dataset_id"]
    manifest = verify_dataset(dataset_dir)
    if manifest["fingerprint"] != origin["dataset_fingerprint"]:
        raise ValueError("CV dataset differs from the source run dataset")
    parts = partition_rows(read_rows(dataset_dir / "observations.csv"), split)
    rows = sorted(parts["train"] + parts["validation"], key=lambda row: row["observation_id"])
    from car_price_ml.usage import assert_not_reserved
    assert_not_reserved(rows, data_dir)
    excluded_ids = sorted(row["observation_id"] for row in parts["test"])
    excluded_groups = sorted({row["group_id"] for row in parts["test"]})
    if set(excluded_groups) & {row["group_id"] for row in rows}:
        raise ValueError("Source Test groups overlap CV development groups")
    folds = group_kfold(rows, n_splits, seed)
    plan = {"schema_version": 1, "strategy": "group_kfold", "seed": seed, "n_splits": n_splits,
            "source_run_id": run_id, "source_split_id": split["split_id"], "dataset_id": origin["dataset_id"],
            "dataset_fingerprint": manifest["fingerprint"], "development_partitions": ["train", "validation"],
            "excluded_partition": "test", "excluded_ids": excluded_ids, "excluded_groups": excluded_groups,
            "folds": folds}
    cv_id = "cv_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    index = {row["observation_id"]: row for row in rows}
    positions = {row["observation_id"]: i for i, row in enumerate(rows)}
    actual = targets(rows)
    estimates = {candidate["name"]: np.full(len(rows), np.nan) for candidate in candidates}
    metrics = {candidate["name"]: {"folds": []} for candidate in candidates}
    timings, prediction_rows = [], []
    root = output_dir / "experiments"
    root.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix=".building-cv-", dir=root) as temporary:
        staging = Path(temporary)
        write_json(staging / "folds.json", plan)
        write_json(staging / "candidates.json", {"schema_version": 1, "candidates": candidates})
        for fold in folds:
            training = [index[identifier] for identifier in fold["train"]]
            validation = [index[identifier] for identifier in fold["validation"]]
            fold_seed = (seed + fold["fold"]) % (2 ** 32)
            for candidate in candidates:
                began = time.perf_counter()
                name = candidate["name"]
                bundle = fit_candidate(candidate, training, fold_seed, input_policy)
                predicted = candidate_predictions(bundle, validation)
                train_predicted = candidate_predictions(bundle, training)
                model_path = staging / "fold_models" / f"fold_{fold['fold']:02d}" / (name + ".json")
                model_path.parent.mkdir(parents=True, exist_ok=True)
                write_json(model_path, bundle)
                restored = json.loads(model_path.read_text(encoding="utf-8"))
                if not np.allclose(candidate_predictions(restored, validation), predicted, rtol=1e-12, atol=1e-6):
                    raise ValueError("Saved CV fold model does not reproduce predictions")
                metrics[name]["folds"].append({"fold": fold["fold"], "seed": fold_seed,
                    "train_samples": len(training), "validation_samples": len(validation),
                    "feature_count": len(bundle["preprocessing"]["feature_names"]),
                    "preprocessing_fit_sample_count": bundle["preprocessing"]["fit_sample_count"],
                    "train": regression_metrics(targets(training), train_predicted),
                    "validation": regression_metrics(targets(validation), predicted),
                    "unseen_categories": unknown_categories(validation, bundle["preprocessing"]),
                    "linear_converged": bundle["model"]["state"].get("converged"),
                    "linear_iterations": bundle["model"]["state"].get("n_iterations"),
                    "model_path": model_path.relative_to(staging).as_posix()})
                timings.append({"fold": fold["fold"], "candidate": name, "seconds": time.perf_counter() - began})
                for row, value in zip(validation, predicted):
                    estimates[name][positions[row["observation_id"]]] = value
                    prediction_rows.append({"candidate": name, "fold": fold["fold"],
                        "observation_id": row["observation_id"], "group_id": row["group_id"],
                        "brand": row.get("brand"), "model": row.get("model"), "car_age": row.get("car_age"),
                        "location": row.get("location"), "body_type": row.get("body_type"),
                        "actual_price_vnd": float(row["price"]), "predicted_price_vnd": float(value)})
        for candidate in candidates:
            name, predicted = candidate["name"], estimates[candidate["name"]]
            metrics[name]["pooled_oof"] = regression_metrics(actual, predicted)
            metrics[name]["fold_summary"] = fold_summary([fold["validation"] for fold in metrics[name]["folds"]])
            for field in ("brand", "model", "car_age", "location", "body_type"):
                metrics[name]["by_" + field] = subgroup_metrics(rows, actual, predicted, field)
        selected = min(metrics, key=lambda name: (metrics[name]["pooled_oof"]["mae_vnd"], name))
        write_json(staging / "metrics.json", metrics)
        columns = ("candidate", "fold", "observation_id", "group_id", "brand", "model", "car_age", "location",
                   "body_type", "actual_price_vnd", "predicted_price_vnd")
        atomic_csv(staging / "oof_predictions.csv", columns,
                   sorted(prediction_rows, key=lambda row: (row["candidate"], row["observation_id"])))
        metadata = {"schema_version": 1, "kind": "group_cross_validation", "cv_id": cv_id,
            "created_at": datetime.now(timezone.utc).isoformat(), "source_run_id": run_id,
            "source_model_sha256": origin["model_sha256"], "source_split_sha256": origin["split_sha256"],
            "source_test_previously_evaluated": origin["test_evaluated"], "dataset_id": origin["dataset_id"],
            "dataset_fingerprint": manifest["fingerprint"], "seed": seed, "n_splits": n_splits,
            "development_samples": len(rows), "development_groups": len({row["group_id"] for row in rows}),
            "excluded_test_samples": len(excluded_ids), "excluded_test_groups": len(excluded_groups),
            "excluded_test_evaluated_by_cv": False, "candidates": candidates,
            "config_fingerprint": fingerprint(candidates), "fold_plan_fingerprint": fingerprint(plan),
            "selected_candidate": selected, "selection_metric": "pooled_oof_mae_vnd",
            "selection_is_development_only": True, "small_dataset_run": origin["small_dataset_run"],
            "source_sha256": source_hash(), "git_commit": git_commit(), "python_version": platform.python_version(),
            "input_policy": input_policy,
            "dependencies": {name: importlib.metadata.version(name) for name in ("numpy", "matplotlib")},
            "seconds": time.perf_counter() - started, "timings": timings,
            "pooled_scores": {name: result["pooled_oof"] for name, result in metrics.items()}}
        (staging / "report.md").write_text(cv_report(metadata, metrics), encoding="utf-8")
        metadata["artifacts"] = {path.relative_to(staging).as_posix(): sha256_file(path)
                                 for path in sorted(staging.rglob("*")) if path.is_file()}
        write_json(staging / "manifest.json", metadata)
        staging.rename(root / cv_id)
    return metadata


def cv_report(metadata, metrics):
    lines = ["# Grouped Cross Validation", "", f"CV: `{metadata['cv_id']}`",
             f"Source run: `{metadata['source_run_id']}`; dataset: `{metadata['dataset_id']}`", "",
             f"Development: {metadata['development_samples']} mẫu; {metadata['n_splits']} fold; seed {metadata['seed']}.",
             f"Loại {metadata['excluded_test_samples']} mẫu Test nguồn khỏi mọi fold. CV không đánh giá Test.", "",
             "| Cấu hình | OOF MAE (triệu VND) | OOF RMSE (triệu VND) | OOF R² | MAE fold mean ± std (triệu VND) |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for name in sorted(metrics, key=lambda key: (metrics[key]["pooled_oof"]["mae_vnd"], key)):
        score, summary = metrics[name]["pooled_oof"], metrics[name]["fold_summary"]["mae_vnd"]
        r2 = "N/A" if score["r2"] is None else f"{score['r2']:.4f}"
        lines.append(f"| {name} | {score['mae_million_vnd']:.3f} | {score['rmse_million_vnd']:.3f} | {r2} | "
                     f"{summary['mean'] / 1_000_000:.3f} ± {summary['std'] / 1_000_000:.3f} |")
    lines.extend(["", f"Cấu hình được chọn trên dữ liệu phát triển: **{metadata['selected_candidate']}**.", "",
        "Pooled OOF tính trên mỗi mẫu đúng một lần; RMSE/R² được tính lại trên toàn bộ dự đoán OOF, không lấy trung bình metric fold.",
        "Mean/std fold dùng trọng số bằng nhau và std quần thể (ddof=0); đây không phải khoảng tin cậy.",
        "Mỗi fold fit mới median/scaler/vocabulary và model trên phần Train của fold; lưu artifact và kiểm tra save-load.",
        "Kết quả dùng chọn cấu hình trên dữ liệu phát triển; cần Test độc lập mới để đánh giá phiên bản tiếp theo.",
        "Lệnh CV không thay model mặc định của run nguồn và không refit model triển khai.",
        "Nhóm hiện dựa trên source/listing_id; chưa nhận diện cùng xe dưới ID khác hoặc đánh giá theo thời gian."])
    return "\n".join(lines) + "\n"


def load_cv(cv_id, output_dir=Path(".")):
    if not isinstance(cv_id, str) or not SAFE_ID.fullmatch(cv_id):
        raise ValueError("Invalid CV ID")
    folder = Path(output_dir).resolve() / "experiments" / cv_id
    metadata = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if metadata.get("schema_version") != 1 or metadata.get("kind") != "group_cross_validation" or metadata.get("cv_id") != cv_id:
        raise ValueError("Unsupported or mismatched CV manifest")
    for name, expected in metadata["artifacts"].items():
        relative = Path(name)
        if relative.is_absolute() or relative.drive or ".." in relative.parts or sha256_file(folder / relative) != expected:
            raise ValueError("CV artifact hash mismatch")
    plan = json.loads((folder / "folds.json").read_text(encoding="utf-8"))
    config = json.loads((folder / "candidates.json").read_text(encoding="utf-8"))
    if fingerprint(plan) != metadata["fold_plan_fingerprint"] or fingerprint(config["candidates"]) != metadata["config_fingerprint"]:
        raise ValueError("CV plan/config fingerprint mismatch")
    if "input_policy" in metadata:
        source, bundle, _ = load_run(metadata["source_run_id"], output_dir)
        if (source["model_sha256"] != metadata["source_model_sha256"] or
                bundle["preprocessing"].get("input_policy") != metadata["input_policy"]):
            raise ValueError("CV input policy differs from the saved source model")
    return metadata, plan, json.loads((folder / "metrics.json").read_text(encoding="utf-8"))


def verify_cv_predictions(cv_id, data_dir=Path("data"), output_dir=Path(".")):
    metadata, plan, metrics = load_cv(cv_id, output_dir)
    folder = Path(output_dir).resolve() / "experiments" / cv_id
    dataset = Path(data_dir) / "ml" / metadata["dataset_id"]
    if verify_dataset(dataset)["fingerprint"] != metadata["dataset_fingerprint"]:
        raise ValueError("CV dataset fingerprint mismatch")
    all_rows = read_rows(dataset / "observations.csv")
    excluded_ids, excluded_groups = set(plan["excluded_ids"]), set(plan["excluded_groups"])
    rows = [row for row in all_rows if row["observation_id"] not in excluded_ids]
    if len(rows) != metadata["development_samples"] or excluded_groups & {row["group_id"] for row in rows}:
        raise ValueError("CV development rows overlap source Test")
    validate_folds(rows, plan["folds"])
    index = {row["observation_id"]: row for row in rows}
    prediction_rows = read_rows(folder / "oof_predictions.csv")
    predictions_by_key = {(row["candidate"], row["observation_id"]): float(row["predicted_price_vnd"])
                          for row in prediction_rows}
    if len(predictions_by_key) != len(prediction_rows) or len(predictions_by_key) != len(rows) * len(metadata["candidates"]):
        raise ValueError("CV OOF predictions do not cover each candidate/observation")
    restored_models = 0
    for candidate in metadata["candidates"]:
        for result in metrics[candidate["name"]]["folds"]:
            fold = plan["folds"][result["fold"]]
            validation = [index[identifier] for identifier in fold["validation"]]
            state = json.loads((folder / result["model_path"]).read_text(encoding="utf-8"))
            expected = [predictions_by_key[candidate["name"], row["observation_id"]] for row in validation]
            if state["preprocessing"]["fit_sample_count"] != len(fold["train"]) or not np.allclose(
                    candidate_predictions(state, validation), expected, rtol=1e-12, atol=1e-6):
                raise ValueError("Restored CV fold predictions differ from saved OOF predictions")
            restored_models += 1
    return {"cv_id": cv_id, "fold_models_verified": restored_models, "oof_rows_verified": len(predictions_by_key),
            "development_samples": len(rows), "excluded_test_samples": len(excluded_ids), "test_evaluated": False}
