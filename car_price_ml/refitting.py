"""Refit the CV-selected configuration on development rows, without Test."""

from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import platform
import tempfile
import uuid

import numpy as np

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.cross_validation import fit_candidate, load_cv
from car_price_ml.data import SAFE_ID, git_commit, sha256_file, verify_dataset, write_json
from car_price_ml.models.baseline import MedianBaseline
from car_price_ml.models.serialization import model_payload
from car_price_ml.quality import read_rows
from car_price_ml.splitting import validate_folds
from car_price_ml.training import source_hash, targets


def refit(cv_id, data_dir=Path("data"), output_dir=Path(".")):
    data_dir, output_dir = Path(data_dir).resolve(), Path(output_dir).resolve()
    cv, plan, metrics = load_cv(cv_id, output_dir)
    expected = min(metrics, key=lambda name: (metrics[name]["pooled_oof"]["mae_vnd"], name))
    if cv["selected_candidate"] != expected:
        raise ValueError("CV selection does not match its saved OOF metric")
    candidate = next(item for item in cv["candidates"] if item["name"] == expected)
    dataset_dir = data_dir / "ml" / cv["dataset_id"]
    manifest = verify_dataset(dataset_dir)
    if manifest["fingerprint"] != cv["dataset_fingerprint"]:
        raise ValueError("Refit dataset differs from CV dataset")
    excluded_ids, excluded_groups = set(plan["excluded_ids"]), set(plan["excluded_groups"])
    rows = sorted((row for row in read_rows(dataset_dir / "observations.csv")
                   if row["observation_id"] not in excluded_ids), key=lambda row: row["observation_id"])
    from car_price_ml.usage import assert_not_reserved
    assert_not_reserved(rows, data_dir)
    validate_folds(rows, plan["folds"])
    groups = sorted({row["group_id"] for row in rows})
    if len(rows) != cv["development_samples"] or set(groups) & excluded_groups:
        raise ValueError("Refit development rows overlap original Test or differ from CV")
    input_policy = cv.get("input_policy")
    fitted = fit_candidate(candidate, rows, cv["seed"], input_policy)
    y = targets(rows)
    from car_price_ml.feature_policy_20261211 import apply_rows
    normalized_rows = apply_rows(rows, input_policy)
    models = {"global_median": model_payload(MedianBaseline().fit(normalized_rows, y)),
              "grouped_median": model_payload(MedianBaseline(grouped=True, min_group_size=20).fit(normalized_rows, y)),
              candidate["model"]: fitted["model"]}
    run_id = "refit_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8]
    bundle = {"schema_version": 2, "kind": "cv_refit", "run_id": run_id, "cv_id": cv_id,
              "dataset_id": cv["dataset_id"], "dataset_fingerprint": manifest["fingerprint"],
              "selected_model": candidate["model"], "selected_candidate": candidate,
              "target": "asking_price_vnd", "target_scale_vnd": 1_000_000,
              "preprocessing": fitted["preprocessing"], "models": models,
              "scope": {"condition": "used", "min_seats": 4, "max_seats": 9, "timezone": "UTC+07:00"}}
    training_ids = {"observation_ids": [row["observation_id"] for row in rows], "group_ids": groups,
                    "excluded_original_test_ids": sorted(excluded_ids), "excluded_original_test_groups": sorted(excluded_groups)}
    estimated = refit_predictions(bundle, rows)
    metadata = {"schema_version": 1, "kind": "cv_refit", "run_id": run_id, "cv_id": cv_id,
                "created_at": datetime.now(timezone.utc).isoformat(), "dataset_id": cv["dataset_id"],
                "dataset_fingerprint": manifest["fingerprint"], "source_sha256": source_hash(),
                "git_commit": git_commit(), "python_version": platform.python_version(),
                "dependencies": {"numpy": importlib.metadata.version("numpy")},
                "source_cv_manifest_sha256": sha256_file(output_dir / "experiments" / cv_id / "manifest.json"),
                "cv_config_fingerprint": cv["config_fingerprint"], "cv_fold_plan_fingerprint": cv["fold_plan_fingerprint"],
                "selected_candidate": candidate, "selected_model": candidate["model"], "seed": cv["seed"],
                "selection_metric": "source_cv_pooled_oof_mae_vnd", "cv_score": metrics[expected]["pooled_oof"],
                "fit_partition": "source_train_plus_validation", "fit_samples": len(rows), "fit_groups": len(groups),
                "feature_count": len(fitted["preprocessing"]["feature_names"]),
                "test_evaluated": False, "excluded_original_test_samples": len(excluded_ids),
                "small_dataset_run": cv["small_dataset_run"],
                "linear_converged": fitted["model"]["state"].get("converged"),
                "development_scores": refit_scores(bundle, rows)}
    experiments, saved = output_dir / "experiments", output_dir / "saved_models"
    experiments.mkdir(parents=True, exist_ok=True)
    saved.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".building-refit-", dir=experiments) as temporary:
        staging = Path(temporary)
        model_staging = staging / "model"
        model_staging.mkdir()
        write_json(model_staging / "bundle.json", bundle)
        write_json(staging / "training_ids.json", training_ids)
        atomic_csv(staging / "development_predictions.csv", ("observation_id", "group_id", "actual_price_vnd", *models),
                   ({"observation_id": row["observation_id"], "group_id": row["group_id"], "actual_price_vnd": float(row["price"]),
                     **{name: float(values[i]) for name, values in estimated.items()}} for i, row in enumerate(rows)))
        restored = json.loads((model_staging / "bundle.json").read_text(encoding="utf-8"))
        for name, values in refit_predictions(restored, rows).items():
            if not np.allclose(values, estimated[name], rtol=1e-12, atol=1e-6):
                raise ValueError("Saved refit model does not reproduce predictions")
        metadata["model_sha256"] = sha256_file(model_staging / "bundle.json")
        metadata["training_ids_sha256"] = sha256_file(staging / "training_ids.json")
        metadata["development_predictions_sha256"] = sha256_file(staging / "development_predictions.csv")
        write_json(staging / "manifest.json", metadata)
        (staging / "report.md").write_text(
            "# Refit ứng viên CV\n\n"
            f"Run: `{run_id}`; CV: `{cv_id}`.\n\n"
            f"Cấu hình: `{candidate['name']}`; fit {len(rows)} mẫu development, loại {len(excluded_ids)} mẫu Test cũ.\n\n"
            f"OOF MAE nguồn: {metadata['cv_score']['mae_million_vnd']:.3f} triệu VND. Đây không phải metric Test của model refit.\n\n"
            "Lưu preprocessing fit mới trên toàn bộ development, model đã chọn và hai baseline để đối chiếu.\n"
            "development_scores là sai số trong mẫu fit; cần đánh giá bằng Test mới theo chính sách đã đóng băng.\n",
            encoding="utf-8")
        model_staging.rename(saved / run_id)
        staging.rename(experiments / run_id)
    return metadata


def refit_predictions(bundle, rows):
    # The original training helper supports all model kinds, while this bundle
    # deliberately contains only the selected model and fixed reference baselines.
    from car_price_ml.models.serialization import model_from_payload
    from car_price_ml.preprocessing import Preprocessor
    from car_price_ml.training import MATRIX_MODELS
    from car_price_ml.feature_policy_20261211 import apply_rows
    matrix = Preprocessor.from_dict(bundle["preprocessing"]).transform(rows)
    normalized_rows = apply_rows(rows, bundle["preprocessing"].get("input_policy"))
    return {name: model_from_payload(payload).predict(matrix) * bundle["target_scale_vnd"] if name in MATRIX_MODELS
            else model_from_payload(payload).predict(normalized_rows) for name, payload in bundle["models"].items()}


def refit_scores(bundle, rows):
    from car_price_ml.evaluation import regression_metrics, subgroup_metrics
    actual = targets(rows)
    result = {}
    for name, estimated in refit_predictions(bundle, rows).items():
        result[name] = {"overall": regression_metrics(actual, estimated)}
        for field in ("brand", "model", "car_age", "location", "body_type"):
            result[name]["by_" + field] = subgroup_metrics(rows, actual, estimated, field)
    return result


def load_refit(run_id, output_dir=Path(".")):
    if not isinstance(run_id, str) or not SAFE_ID.fullmatch(run_id):
        raise ValueError("Invalid refit run ID")
    root = Path(output_dir).resolve()
    folder = root / "experiments" / run_id
    metadata = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    model_path = root / "saved_models" / run_id / "bundle.json"
    if (metadata.get("schema_version") != 1 or metadata.get("kind") != "cv_refit" or metadata.get("run_id") != run_id
            or sha256_file(model_path) != metadata["model_sha256"]
            or sha256_file(folder / "training_ids.json") != metadata["training_ids_sha256"]
            or sha256_file(folder / "development_predictions.csv") != metadata["development_predictions_sha256"]):
        raise ValueError("Refit model or training artifact hash/schema mismatch")
    bundle = json.loads(model_path.read_text(encoding="utf-8"))
    ids = json.loads((folder / "training_ids.json").read_text(encoding="utf-8"))
    if (bundle.get("schema_version") != 2 or bundle.get("kind") != "cv_refit" or bundle.get("run_id") != run_id
            or bundle["selected_model"] not in bundle["models"] or bundle["selected_candidate"] != metadata["selected_candidate"]
            or bundle["dataset_id"] != metadata["dataset_id"] or bundle["cv_id"] != metadata["cv_id"]
            or bundle["preprocessing"]["fit_sample_count"] != metadata["fit_samples"]
            or len(ids["observation_ids"]) != metadata["fit_samples"]
            or set(ids["group_ids"]) & set(ids["excluded_original_test_groups"])):
        raise ValueError("Refit bundle/training references do not match")
    return metadata, bundle, ids


def verify_refit(run_id, data_dir=Path("data"), output_dir=Path(".")):
    metadata, bundle, ids = load_refit(run_id, output_dir)
    dataset = Path(data_dir) / "ml" / metadata["dataset_id"]
    if verify_dataset(dataset)["fingerprint"] != metadata["dataset_fingerprint"]:
        raise ValueError("Refit dataset fingerprint mismatch")
    index = {row["observation_id"]: row for row in read_rows(dataset / "observations.csv")}
    rows = [index[identifier] for identifier in ids["observation_ids"]]
    saved_rows = read_rows(Path(output_dir) / "experiments" / run_id / "development_predictions.csv")
    if [row["observation_id"] for row in saved_rows] != ids["observation_ids"]:
        raise ValueError("Refit saved predictions have a different row order")
    for name, values in refit_predictions(bundle, rows).items():
        if not np.allclose(values, [float(row[name]) for row in saved_rows], rtol=1e-12, atol=1e-6):
            raise ValueError("Refit restored predictions differ from saved predictions")
    return {"run_id": run_id, "fit_samples_verified": len(rows), "models_verified": len(bundle["models"]),
            "excluded_original_test_samples": len(ids["excluded_original_test_ids"]), "test_evaluated_by_verification": False}
