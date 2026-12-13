"""Fit on Train, compare on Validation, and reserve Test for explicit evaluation."""

from datetime import datetime, timezone
import importlib.metadata
import hashlib
import json
import os
from pathlib import Path
import platform
import tempfile
import time
import uuid

import numpy as np

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.artifacts import atomic_json
from car_price_ml.data import SAFE_ID, fingerprint, git_commit, sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics, subgroup_metrics
from car_price_ml.models.baseline import MedianBaseline
from car_price_ml.models.linear import OrdinaryLinearRegression, RidgeRegression
from car_price_ml.models.knn import KNNRegressor
from car_price_ml.models.forest import RandomForestRegressor
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.preprocessing import CATEGORICAL, Preprocessor, category
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows, save_split


MODEL_NAMES = ("global_median", "grouped_median", "linear_regression", "ridge_regression", "decision_tree", "random_forest", "knn")
MATRIX_MODELS = ("linear_regression", "ridge_regression", "decision_tree", "random_forest", "knn")


def targets(rows):
    values = np.asarray([float(row["price"]) for row in rows], dtype=np.float64)
    if not len(values) or not np.isfinite(values).all() or np.any(values <= 0):
        raise ValueError("Training and evaluation prices must be positive finite VND values")
    return values


def predictions(bundle, rows):
    from car_price_ml.feature_policy_20261211 import apply_rows
    preprocessor = Preprocessor.from_dict(bundle["preprocessing"])
    matrix = preprocessor.transform(rows)
    result = {}
    for name in MODEL_NAMES:
        if name not in bundle["models"]:
            continue
        model = model_from_payload(bundle["models"][name])
        result[name] = model.predict(matrix) * bundle["target_scale_vnd"] if name in MATRIX_MODELS else model.predict(apply_rows(rows, bundle["preprocessing"].get("input_policy")))
    return result


def unknown_categories(rows, preprocessing):
    from car_price_ml.feature_policy_20261211 import apply_rows
    rows = apply_rows(rows, preprocessing.get("input_policy"))
    result = {}
    for field in CATEGORICAL:
        vocab = preprocessing["vocabularies"][field]
        seen = set(vocab["known"]) | set(vocab["rare"])
        result[field] = sum(category(row.get(field)) is not None and category(row.get(field)) not in seen for row in rows)
    return result


def score_models(bundle, rows):
    actual, estimates = targets(rows), predictions(bundle, rows)
    return {name: {"overall": regression_metrics(actual, estimated),
                   "by_brand": subgroup_metrics(rows, actual, estimated, "brand"),
                   "by_model": subgroup_metrics(rows, actual, estimated, "model"),
                   "by_car_age": subgroup_metrics(rows, actual, estimated, "car_age")}
            for name, estimated in estimates.items()}


def source_hash():
    root = Path(__file__).parent
    return fingerprint({path.relative_to(root).as_posix():
                        hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                        for path in sorted(root.rglob("*.py"))})


def train(dataset_id, data_dir=Path("data"), output_dir=Path("."), seed=42, min_samples=500,
          learning_rate=0.03, max_iterations=10000, ridge=0.01, min_category_count=5,
          min_group_size=20, plots=True, tree_max_depth=8, tree_min_samples_leaf=2,
          usage_id=None, review_id=None, split_id=None, include_knn=False, knn_neighbors=5,
          tree_min_samples_split=2, tree_max_features=None, include_forest=False,
          forest_n_estimators=20, forest_max_depth=10, forest_min_samples_leaf=2,
          forest_min_samples_split=2, forest_max_features="sqrt", tree_min_impurity_decrease=0.0,
          forest_min_impurity_decrease=0.0, knn_weights="uniform"):
    if not SAFE_ID.fullmatch(dataset_id):
        raise ValueError("Invalid dataset ID")
    if not isinstance(min_samples, int) or min_samples < 3:
        raise ValueError("min_samples must be at least three")
    ridge_model = RidgeRegression(learning_rate=learning_rate, max_iterations=max_iterations, ridge=ridge)
    data_dir, output_dir = Path(data_dir).resolve(), Path(output_dir).resolve()
    dataset_dir = data_dir / "ml" / dataset_id
    manifest = verify_dataset(dataset_dir)
    usage_check = None
    if usage_id is None and any((data_dir / "reviews").glob("usage-*/manifest.json")):
        raise ValueError("Historical usage ledgers exist; supply --usage-id and use a development dataset excluding protected Test groups")
    if review_id and not usage_id:
        raise ValueError("--review-id requires --usage-id")
    if usage_id:
        from car_price_ml.usage import check_usage
        usage_check = check_usage(usage_id, dataset_id, "development", data_dir, output_dir, review_id)
        if not usage_check["allowed"]:
            raise ValueError(f"Dataset contains {usage_check['blocked_group_count']} protected Test/candidate groups; run prepare-development first")
    rows = read_rows(dataset_dir / "observations.csv")
    from car_price_ml.usage import assert_not_reserved
    assert_not_reserved(rows, data_dir)
    if len(rows) < min_samples:
        raise ValueError(f"Dataset has {len(rows)} samples; at least {min_samples} required for this run")
    if split_id is None:
        split, split_path = save_split(dataset_dir, data_dir, seed)
    else:
        if not isinstance(split_id, str) or not SAFE_ID.fullmatch(split_id):
            raise ValueError("Invalid saved split ID")
        split_path = data_dir / "splits" / (split_id + ".json")
        split = json.loads(split_path.read_text(encoding="utf-8"))
        payload = {key: value for key, value in split.items() if key != "split_id"}
        if (split.get("split_id") != split_id or split_id != "group-" + fingerprint(payload)[:16]
                or split.get("dataset_id") != dataset_id
                or split.get("dataset_fingerprint") != manifest["fingerprint"]
                or split.get("seed") != seed):
            raise ValueError("Saved split fingerprint, dataset or seed does not match")
    parts = partition_rows(rows, split)
    training, validation = parts["train"], parts["validation"]
    started = time.perf_counter()
    from car_price_ml.feature_policy_20261211 import apply_rows, new_policy
    input_policy = new_policy()
    preprocessor = Preprocessor(min_category_count=min_category_count, input_policy=input_policy)
    matrix = preprocessor.fit_transform(training)
    y_train = targets(training)
    normalized_training = apply_rows(training, input_policy)
    fitted = {"global_median": MedianBaseline().fit(normalized_training, y_train),
              "grouped_median": MedianBaseline(grouped=True, min_group_size=min_group_size).fit(normalized_training, y_train),
              "linear_regression": OrdinaryLinearRegression(learning_rate=learning_rate, max_iterations=max_iterations).fit(matrix, y_train / 1_000_000),
              "ridge_regression": ridge_model.fit(matrix, y_train / 1_000_000),
              "decision_tree": DecisionTreeRegressor(max_depth=tree_max_depth, min_samples_leaf=tree_min_samples_leaf,
                                                      min_samples_split=tree_min_samples_split, max_features=tree_max_features,
                                                      min_impurity_decrease=tree_min_impurity_decrease,
                                                      seed=seed).fit(matrix, y_train / 1_000_000)}
    if include_forest:
        fitted["random_forest"] = RandomForestRegressor(
            n_estimators=forest_n_estimators, max_depth=forest_max_depth,
            min_samples_leaf=forest_min_samples_leaf, min_samples_split=forest_min_samples_split,
            max_features=forest_max_features, min_impurity_decrease=forest_min_impurity_decrease,
            seed=seed).fit(matrix, y_train / 1_000_000)
    if include_knn:
        fitted["knn"] = KNNRegressor(n_neighbors=knn_neighbors, weights=knn_weights).fit(matrix, y_train / 1_000_000)
    model_names = tuple(fitted)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    bundle = {"schema_version": 1, "run_id": run_id, "dataset_id": dataset_id,
              "dataset_fingerprint": manifest["fingerprint"], "split_id": split["split_id"],
              "target": "asking_price_vnd", "target_scale_vnd": 1_000_000,
              "preprocessing": preprocessor.to_dict(),
              "models": {name: model_payload(model) for name, model in fitted.items()},
              "scope": {"condition": "used", "min_seats": 4, "max_seats": 9, "timezone": "UTC+07:00"}}
    validation_scores = score_models(bundle, validation)
    bundle["selected_model"] = min(model_names, key=lambda name: validation_scores[name]["overall"]["mae_vnd"])
    metadata = {"schema_version": 1, "run_id": run_id, "dataset_id": dataset_id,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "dataset_fingerprint": manifest["fingerprint"], "dataset_artifacts": manifest["artifacts"],
                "split_id": split["split_id"], "source_split_path": str(split_path), "seed": seed,
                "partition_sizes": {name: len(part) for name, part in parts.items()},
                "feature_count": matrix.shape[1], "preprocessing_fit_partition": "train",
                "selected_model": bundle["selected_model"], "selection_metric": "validation_mae_vnd",
                "validation_scores": validation_scores, "train_scores": score_models(bundle, training),
                "validation_unseen_categories": unknown_categories(validation, bundle["preprocessing"]),
                "test_evaluated": False, "fit_seconds": time.perf_counter() - started,
                "git_commit": git_commit(), "source_sha256": source_hash(), "python_version": platform.python_version(),
                "dependencies": {name: importlib.metadata.version(name) for name in ("numpy", "matplotlib", "requests", "beautifulsoup4")},
                "config": {"min_samples": min_samples, "min_category_count": min_category_count,
                           "min_group_size": min_group_size, **fitted["linear_regression"].params,
                           "ridge_regression": fitted["ridge_regression"].params,
                           "decision_tree": fitted["decision_tree"].params,
                           "random_forest": fitted["random_forest"].params if include_forest else None,
                           "knn": fitted["knn"].params if include_knn else None},
                "linear_converged": fitted["linear_regression"].converged,
                "ridge_converged": fitted["ridge_regression"].converged,
                "ridge_iterations": fitted["ridge_regression"].n_iterations,
                "small_dataset_run": len(rows) < 500,
                "linear_iterations": fitted["linear_regression"].n_iterations}
    if usage_check:
        metadata["usage_preflight"] = {key: value for key, value in usage_check.items() if key != "blocked_groups"}
    experiments_root, models_root = output_dir / "experiments", output_dir / "saved_models"
    experiments_root.mkdir(parents=True, exist_ok=True)
    models_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".building-", dir=experiments_root) as temporary:
        staging = Path(temporary)
        model_staging = staging / "model"
        model_staging.mkdir()
        write_json(model_staging / "bundle.json", bundle)
        metadata["model_sha256"] = sha256_file(model_staging / "bundle.json")
        write_json(staging / "splits.json", split)
        metadata["split_sha256"] = sha256_file(staging / "splits.json")
        estimates = predictions(bundle, validation)
        prediction_rows = [{"observation_id": row["observation_id"], "group_id": row["group_id"],
                            "brand": row.get("brand"), "model": row.get("model"), "actual_price_vnd": float(row["price"]),
                            **{name: float(estimates[name][i]) for name in model_names}}
                           for i, row in enumerate(validation)]
        atomic_csv(staging / "validation_predictions.csv", ("observation_id", "group_id", "brand", "model", "actual_price_vnd", *model_names), prediction_rows)
        write_json(staging / "metrics.json", {"train": metadata["train_scores"], "validation": validation_scores})
        write_json(staging / "train_eda.json", train_eda(training))
        if plots:
            make_plots(staging, experiments_root, fitted["linear_regression"], fitted["ridge_regression"], training, validation,
                       estimates[bundle["selected_model"]], bundle["selected_model"])
        write_json(staging / "manifest.json", metadata)
        (staging / "report.md").write_text(training_report(metadata), encoding="utf-8")
        # Check serialized inference before publishing either directory.
        restored = json.loads((model_staging / "bundle.json").read_text(encoding="utf-8"))
        restored_estimates = predictions(restored, validation)
        for name in model_names:
            if not np.allclose(restored_estimates[name], estimates[name], rtol=1e-12, atol=1e-6):
                raise ValueError("Saved model does not reproduce predictions")
        model_staging.rename(models_root / run_id)
        staging.rename(experiments_root / run_id)
    return metadata


def train_eda(rows):
    from collections import Counter
    result = {"partition": "train", "n_samples": len(rows),
              "coverage": {field: dict(sorted(Counter(str(row.get(field) or "unknown") for row in rows).items()))
                           for field in ("brand", "model", "year", "location", "fuel")}}
    prices = targets(rows)
    result["price_vnd"] = {"min": float(prices.min()), "max": float(prices.max()),
                           "mean": float(prices.mean()), "median": float(np.median(prices)), "std": float(prices.std())}
    return result


def make_plots(staging, experiments_root, linear, ridge, training, validation, predicted, selected_model):
    os.environ.setdefault("MPLCONFIGDIR", str(experiments_root / ".matplotlib"))
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(linear.loss_history, label="Linear: MSE")
    ax.plot(ridge.loss_history, label="Ridge: MSE + penalty")
    ax.set(xlabel="Iteration", ylabel="Training objective", title="Batch Gradient Descent")
    ax.legend()
    fig.tight_layout()
    fig.savefig(staging / "training_loss.png", dpi=150)
    plt.close(fig)
    actual = targets(validation) / 1_000_000
    predicted = predicted / 1_000_000
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].scatter(actual, predicted, s=15, alpha=0.6)
    limits = [min(actual.min(), predicted.min()), max(actual.max(), predicted.max())]
    axes[0].plot(limits, limits, linestyle="--", color="gray")
    axes[0].set(xlabel="Actual asking price (million VND)", ylabel="Predicted price (million VND)")
    axes[1].scatter(predicted, predicted - actual, s=15, alpha=0.6)
    axes[1].axhline(0, color="gray", linestyle="--")
    axes[1].set(xlabel="Predicted price (million VND)", ylabel="Residual (million VND)")
    fig.suptitle("Validation: " + selected_model)
    fig.tight_layout()
    fig.savefig(staging / "validation_diagnostics.png", dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(targets(training) / 1_000_000, bins=30)
    ax.set(xlabel="Asking price (million VND)", ylabel="Train samples", title="Train price distribution")
    fig.tight_layout()
    fig.savefig(staging / "train_price_distribution.png", dpi=150)
    plt.close(fig)


def training_report(metadata):
    lines = ["# Thực nghiệm các mô hình dự đoán giá xe", "", f"Run: `{metadata['run_id']}`",
             f"Dataset: `{metadata['dataset_id']}`", "", f"Số mẫu: {metadata['partition_sizes']}",
             f"Preprocessing fit trên Train: {metadata['feature_count']} feature.", "",
             "| Mô hình | Validation MAE (triệu đồng) | RMSE (triệu đồng) | R² | Số mẫu |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for name in metadata["validation_scores"]:
        score = metadata["validation_scores"][name]["overall"]
        r2 = f"{score['r2']:.4f}" if score["r2"] is not None else "N/A"
        lines.append(f"| {name} | {score['mae_million_vnd']:.3f} | {score['rmse_million_vnd']:.3f} | {r2} | {score['n_samples']} |")
    lines.extend(["", f"Chọn tạm thời bằng MAE trên Validation: **{metadata['selected_model']}**.",
                  f"Gradient Descent: {metadata['linear_iterations']} bước; converged={metadata['linear_converged']}.",
                  f"Ridge: {metadata['ridge_iterations']} bước; converged={metadata['ridge_converged']}; lambda={metadata['config']['ridge_regression']['ridge']}.",
                  "", "Test chưa được đánh giá trong lệnh train. Đây là kết quả thực nghiệm trên giá rao bán, không phải giá giao dịch.",
                  "Sai số theo hãng/model/tuổi xe và số mẫu nằm trong metrics.json; nhóm ít mẫu cần được diễn giải thận trọng.",
                  "Giới hạn: nhóm hiện dựa trên source/listing_id; cùng xe đăng lại dưới ID khác vẫn có thể chưa được nhận diện.",
                  "Các thử nghiệm này chưa chứng minh khả năng dự đoán trên thị trường hoặc thời điểm khác."])
    if "knn" in metadata["validation_scores"]:
        lines.extend(["", "KNN dự đoán trên Train có thể dùng chính điểm đang xét làm hàng xóm; metric Train mang tính lạc quan."])
    selected_mae = metadata["validation_scores"][metadata["selected_model"]]["overall"]["mae_vnd"]
    for baseline in ("global_median", "grouped_median"):
        baseline_mae = metadata["validation_scores"][baseline]["overall"]["mae_vnd"]
        gain = baseline_mae - selected_mae
        relative = f" ({100 * gain / baseline_mae:.2f}%)" if baseline_mae else " (tỷ lệ N/A vì MAE baseline bằng 0)"
        lines.extend(["", f"Giảm MAE của mô hình được chọn so với {baseline}: {gain / 1_000_000:.3f} triệu đồng{relative}."])
    if metadata["small_dataset_run"]:
        lines.extend(["", "Dataset dưới 500 mẫu: lần chạy này phục vụ thử pipeline, cần mở rộng dữ liệu trước khi kết luận."])
    return "\n".join(lines) + "\n"


def load_run(run_id, output_dir=Path(".")):
    if not SAFE_ID.fullmatch(run_id):
        raise ValueError("Invalid run ID")
    output_dir = Path(output_dir).resolve()
    experiment = output_dir / "experiments" / run_id
    metadata = json.loads((experiment / "manifest.json").read_text(encoding="utf-8"))
    model_path = output_dir / "saved_models" / run_id / "bundle.json"
    if sha256_file(model_path) != metadata["model_sha256"] or sha256_file(experiment / "splits.json") != metadata["split_sha256"]:
        raise ValueError("Model or split artifact hash mismatch")
    bundle = json.loads(model_path.read_text(encoding="utf-8"))
    split = json.loads((experiment / "splits.json").read_text(encoding="utf-8"))
    if bundle.get("schema_version") != 1 or bundle["run_id"] != run_id or metadata["run_id"] != run_id:
        raise ValueError("Unsupported or mismatched model bundle")
    if bundle["dataset_id"] != metadata["dataset_id"] or split["split_id"] != bundle["split_id"]:
        raise ValueError("Run dataset/split references do not match")
    return metadata, bundle, split


def evaluate(run_id, data_dir=Path("data"), output_dir=Path("."), partition="validation"):
    if partition not in ("validation", "test"):
        raise ValueError("Evaluation partition must be validation or test")
    metadata, bundle, split = load_run(run_id, output_dir)
    if bundle["selected_model"] not in MODEL_NAMES:
        raise ValueError("Run lịch sử chọn model không còn hỗ trợ; xem metrics đã lưu hoặc huấn luyện run mới")
    folder = Path(data_dir) / "ml" / metadata["dataset_id"]
    manifest = verify_dataset(folder)
    if manifest["fingerprint"] != bundle["dataset_fingerprint"]:
        raise ValueError("Evaluation dataset differs from training dataset")
    rows = partition_rows(read_rows(folder / "observations.csv"), split)[partition]
    scores = score_models(bundle, rows)
    result = {"run_id": run_id, "partition": partition, "scores": scores, "selected_model": bundle["selected_model"]}
    destination = Path(output_dir) / "experiments" / run_id / "evaluations"
    destination.mkdir(parents=True, exist_ok=True)
    filename = partition + "_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f") + ".json"
    write_json(destination / filename, result)
    if partition == "test":
        metadata["test_evaluated"] = True
        atomic_json(Path(output_dir) / "experiments" / run_id / "manifest.json", metadata)
    return result
