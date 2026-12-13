import argparse
import csv
import json
from pathlib import Path
import sys

from car_price_ml.data import SAFE_ID, prepare_data
from car_price_ml.quality import write_quality


def max_features_argument(value):
    if value.lower() in ("none", "all"):
        return None
    if value.lower() == "sqrt":
        return "sqrt"
    try:
        result = int(value) if value.isdigit() else float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use all, sqrt, a positive integer or a fraction in (0, 1]") from exc
    if (isinstance(result, int) and result >= 1) or (isinstance(result, float) and 0 < result <= 1):
        return result
    raise argparse.ArgumentTypeError("Use all, sqrt, a positive integer or a fraction in (0, 1]")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Reproducible datasets for used-car asking-price prediction")
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare-data", help="Build a versioned used-car dataset from raw snapshots")
    prepare.add_argument("--data-dir", type=Path, default=Path("data"))
    prepare.add_argument("--run-id", action="append", help="Snapshot ID; repeat to combine snapshots. Default: all raw CSV snapshots")
    quality = commands.add_parser("quality", help="Verify dataset hashes and regenerate the JSON/Markdown quality audit")
    quality.add_argument("--data-dir", type=Path, default=Path("data"))
    quality.add_argument("--dataset-id", required=True)
    audit = commands.add_parser("audit-data", help="Trace low-mileage flags to frozen raw and matching saved HTML")
    audit.add_argument("--data-dir", type=Path, default=Path("data"))
    audit.add_argument("--dataset-id", required=True)
    verify_audit = commands.add_parser("verify-audit", help="Verify hashes of a saved source-data audit")
    verify_audit.add_argument("--data-dir", type=Path, default=Path("data"))
    verify_audit.add_argument("--audit-id", required=True)
    usage = commands.add_parser("build-usage", help="Freeze group roles from all local datasets/experiments/holdouts")
    usage.add_argument("--data-dir", type=Path, default=Path("data"))
    usage.add_argument("--output-dir", type=Path, default=Path("."))
    verify_usage = commands.add_parser("verify-usage", help="Verify a frozen group-usage ledger offline")
    verify_usage.add_argument("--data-dir", type=Path, default=Path("data"))
    verify_usage.add_argument("--usage-id", required=True)
    check_usage = commands.add_parser("check-usage", help="Preflight a dataset for development or a fresh Test; exit 2 if blocked")
    check_usage.add_argument("--data-dir", type=Path, default=Path("data"))
    check_usage.add_argument("--output-dir", type=Path, default=Path("."))
    check_usage.add_argument("--usage-id", required=True)
    check_usage.add_argument("--dataset-id", required=True)
    check_usage.add_argument("--purpose", choices=("development", "fresh-test"), required=True)
    check_usage.add_argument("--review-id", help="Also quarantine duplicate candidates connected to protected groups")
    review = commands.add_parser("review-listings", help="Review seller evidence and duplicate candidates from saved HTML only")
    review.add_argument("--data-dir", type=Path, default=Path("data"))
    review.add_argument("--dataset-id", required=True)
    review.add_argument("--usage-id", required=True)
    verify_review = commands.add_parser("verify-listings", help="Verify a saved listing review without reading live responses")
    verify_review.add_argument("--data-dir", type=Path, default=Path("data"))
    verify_review.add_argument("--review-id", required=True)
    development = commands.add_parser("prepare-development", help="Version a development subset excluding historic Tests and candidate neighbors")
    development.add_argument("--data-dir", type=Path, default=Path("data"))
    development.add_argument("--output-dir", type=Path, default=Path("."))
    development.add_argument("--dataset-id", required=True)
    development.add_argument("--usage-id", required=True)
    development.add_argument("--review-id", required=True)
    split = commands.add_parser("split", help="Save a reproducible 70/15/15 holdout by listing group")
    split.add_argument("--data-dir", type=Path, default=Path("data"))
    split.add_argument("--dataset-id", required=True)
    split.add_argument("--seed", type=int, default=42)
    train = commands.add_parser("train", help="Fit train-only preprocessing and models; KNN is optional")
    train.add_argument("--data-dir", type=Path, default=Path("data"))
    train.add_argument("--dataset-id", required=True)
    train.add_argument("--output-dir", type=Path, default=Path("."))
    train.add_argument("--seed", type=int, default=42)
    train.add_argument("--split-id", help="Use a verified saved split, including source-restricted integration holdouts")
    train.add_argument("--learning-rate", type=float, default=0.03)
    train.add_argument("--max-iterations", type=int, default=10000)
    train.add_argument("--ridge", type=float, default=0.01, help="Positive Ridge penalty for ridge_regression (default 0.01); ordinary linear remains unregularized")
    train.add_argument("--min-category-count", type=int, default=5)
    train.add_argument("--min-group-size", type=int, default=20)
    train.add_argument("--tree-max-depth", type=int, default=8)
    train.add_argument("--tree-min-samples-leaf", type=int, default=2)
    train.add_argument("--tree-min-samples-split", type=int, default=2)
    train.add_argument("--tree-min-impurity-decrease", type=float, default=0.0)
    train.add_argument("--tree-max-features", type=max_features_argument, default=None,
                       help="Features considered at each tree split: all, sqrt, integer or fraction")
    train.add_argument("--include-forest", action="store_true", help="Also fit a NumPy random forest; can be slow")
    train.add_argument("--forest-n-estimators", type=int, default=20)
    train.add_argument("--forest-max-depth", type=int, default=10)
    train.add_argument("--forest-min-samples-leaf", type=int, default=2)
    train.add_argument("--forest-min-samples-split", type=int, default=2)
    train.add_argument("--forest-min-impurity-decrease", type=float, default=0.0)
    train.add_argument("--forest-max-features", type=max_features_argument, default="sqrt",
                       help="Features considered at each forest split: all, sqrt, integer or fraction")
    train.add_argument("--include-knn", action="store_true", help="Also fit and evaluate exact KNN (can use substantial time and storage)")
    train.add_argument("--knn-neighbors", type=int, default=5, help="Number of neighbors for KNN; default 5")
    train.add_argument("--knn-weights", choices=("uniform", "distance", "distance_squared"), default="uniform",
                       help="Neighbor weighting for KNN; default uniform")
    train.add_argument("--allow-small-data", action="store_true", help="Pipeline smoke run with <500 samples; reports label this explicitly")
    train.add_argument("--no-plots", action="store_true")
    train.add_argument("--usage-id", help="Required after a usage ledger exists; block historical Test groups before fitting")
    train.add_argument("--review-id", help="Also block duplicate candidates linked to historic Tests")
    cv = commands.add_parser("cross-validate", help="Grouped CV on source Train+Validation, excluding source Test")
    cv.add_argument("--run-id", required=True, help="Source run whose immutable Test partition will be excluded")
    cv.add_argument("--data-dir", type=Path, default=Path("data"))
    cv.add_argument("--output-dir", type=Path, default=Path("."))
    cv.add_argument("--folds", type=int, default=5)
    cv.add_argument("--seed", type=int, default=42)
    cv.add_argument("--config", type=Path, help="JSON with schema_version=1 and candidate configurations")
    verify_cv = commands.add_parser("verify-cv", help="Verify CV hashes and restore every fold model's OOF predictions")
    verify_cv.add_argument("--cv-id", required=True)
    verify_cv.add_argument("--data-dir", type=Path, default=Path("data"))
    verify_cv.add_argument("--output-dir", type=Path, default=Path("."))
    refit = commands.add_parser("refit", help="Fit the CV-selected candidate on all source development rows")
    refit.add_argument("--cv-id", required=True)
    refit.add_argument("--data-dir", type=Path, default=Path("data"))
    refit.add_argument("--output-dir", type=Path, default=Path("."))
    verify_refit = commands.add_parser("verify-refit", help="Restore refit models and check saved development predictions")
    verify_refit.add_argument("--run-id", required=True)
    verify_refit.add_argument("--data-dir", type=Path, default=Path("data"))
    verify_refit.add_argument("--output-dir", type=Path, default=Path("."))
    freeze = commands.add_parser("freeze-holdout", help="Freeze unseen-group Test criteria before collecting new observations")
    freeze.add_argument("--cv-id", required=True)
    freeze.add_argument("--target-samples", type=int, default=100)
    freeze.add_argument("--data-dir", type=Path, default=Path("data"))
    freeze.add_argument("--output-dir", type=Path, default=Path("."))
    for name, help_text in (("holdout-status", "Count unseen eligible groups under a frozen policy"),
                            ("build-holdout", "Freeze the first eligible new groups required by the policy")):
        holdout = commands.add_parser(name, help=help_text)
        holdout.add_argument("--policy-id", required=True)
        holdout.add_argument("--dataset-id", required=True)
        holdout.add_argument("--data-dir", type=Path, default=Path("data"))
    verify_holdout = commands.add_parser("verify-holdout", help="Verify frozen Test hashes, group exclusion and cutoff")
    verify_holdout.add_argument("--holdout-id", required=True)
    verify_holdout.add_argument("--data-dir", type=Path, default=Path("data"))
    evaluate_holdout = commands.add_parser("evaluate-holdout", help="Evaluate a fixed refit on its frozen independent Test")
    evaluate_holdout.add_argument("--run-id", required=True)
    evaluate_holdout.add_argument("--holdout-id", required=True)
    evaluate_holdout.add_argument("--data-dir", type=Path, default=Path("data"))
    evaluate_holdout.add_argument("--output-dir", type=Path, default=Path("."))
    evaluate = commands.add_parser("evaluate", help="Evaluate a saved run; Test is used only when explicitly selected")
    evaluate.add_argument("--run-id", required=True)
    evaluate.add_argument("--data-dir", type=Path, default=Path("data"))
    evaluate.add_argument("--output-dir", type=Path, default=Path("."))
    evaluate.add_argument("--partition", choices=("validation", "test"), default="validation")
    predict = commands.add_parser("predict", help="Predict asking price from a JSON used-car input")
    predict.add_argument("--run-id", required=True)
    predict.add_argument("--input", type=Path, required=True)
    predict.add_argument("--output-dir", type=Path, default=Path("."))
    predict.add_argument("--observed-at", help="Offset-aware valuation timestamp; overrides valuation_time in JSON")
    predict.add_argument("--model", choices=("global_median", "grouped_median", "linear_regression", "ridge_regression", "decision_tree", "random_forest", "knn"))
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare-development":
            from car_price_ml.development import prepare_development
            from car_price_ml.data import verify_dataset
            folder = prepare_development(args.dataset_id, args.usage_id, args.review_id, args.data_dir, args.output_dir)
            result = verify_dataset(folder)
            print(json.dumps({"dataset_id": result["dataset_id"], "accepted": result["accepted"], "excluded": result["excluded"],
                              "development_filter": result["policy"]["development_filter"]}, ensure_ascii=False))
            return 0
        if args.command in ("build-usage", "verify-usage", "check-usage"):
            from car_price_ml.usage import build_usage, check_usage as preflight, load_usage
            if args.command == "check-usage":
                result = preflight(args.usage_id, args.dataset_id, args.purpose, args.data_dir, args.output_dir, args.review_id)
                print(json.dumps({key: value for key, value in result.items() if key != "blocked_groups"}, ensure_ascii=False))
                return 0 if result["allowed"] else 2
            result = build_usage(args.data_dir, args.output_dir) if args.command == "build-usage" else load_usage(args.usage_id, args.data_dir)[0]
            print(json.dumps({"usage_id": result["id"], "summary": result["summary"]}, ensure_ascii=False))
            return 0
        if args.command in ("review-listings", "verify-listings"):
            from car_price_ml.listing_review import review_listings, load_listing_review
            result = review_listings(args.dataset_id, args.usage_id, args.data_dir) if args.command == "review-listings" else load_listing_review(args.review_id, args.data_dir)[0]
            print(json.dumps({"review_id": result["id"], "dataset_id": result["dataset_id"], "summary": result["summary"]}, ensure_ascii=False))
            return 0
        if args.command == "freeze-holdout":
            from car_price_ml.holdout import freeze_holdout
            result = freeze_holdout(args.cv_id, args.data_dir, args.output_dir, args.target_samples)
            print(json.dumps({key: result[key] for key in ("id", "known_dataset_id", "target_samples", "excluded_group_count")}, ensure_ascii=False))
            return 0
        if args.command in ("holdout-status", "build-holdout", "verify-holdout"):
            from car_price_ml.holdout import build_holdout, holdout_status, load_holdout
            if args.command == "holdout-status":
                result = holdout_status(args.policy_id, args.dataset_id, args.data_dir)
            elif args.command == "build-holdout":
                result = build_holdout(args.policy_id, args.dataset_id, args.data_dir)
            else:
                manifest, _, rows = load_holdout(args.holdout_id, args.data_dir)
                result = {"holdout_id": args.holdout_id, "samples_verified": len(rows), "policy_id": manifest["policy_id"]}
            print(json.dumps(result, ensure_ascii=False))
            return 0
        if args.command in ("refit", "verify-refit"):
            from car_price_ml.refitting import refit as fit_development, verify_refit as verify_development
            result = fit_development(args.cv_id, args.data_dir, args.output_dir) if args.command == "refit" else verify_development(args.run_id, args.data_dir, args.output_dir)
            print(json.dumps({key: result[key] for key in ("run_id", "selected_model", "fit_samples", "excluded_original_test_samples", "test_evaluated") if key in result}
                             if args.command == "refit" else result, ensure_ascii=False))
            return 0
        if args.command == "evaluate-holdout":
            from car_price_ml.holdout_evaluation import evaluate_holdout as evaluate_independent
            result = evaluate_independent(args.run_id, args.holdout_id, args.data_dir, args.output_dir)
            print(json.dumps({"run_id": result["run_id"], "holdout_id": result["holdout_id"],
                              "selected_model": result["selected_model"], "n_samples": result["n_samples"],
                              "scores": {name: value["overall"] for name, value in result["scores"].items()}}, ensure_ascii=False))
            return 0
        if args.command in ("audit-data", "verify-audit"):
            from car_price_ml.audit import audit_data, verify_audit as verify_saved_audit
            result = audit_data(args.dataset_id, args.data_dir) if args.command == "audit-data" else verify_saved_audit(args.audit_id, args.data_dir)
            print(json.dumps({"audit_id": result["audit_id"], "dataset_id": result["dataset_id"],
                              "summary": result["summary"]}, ensure_ascii=False))
            return 0
        if args.command == "cross-validate":
            from car_price_ml.cross_validation import cross_validate
            config = json.loads(args.config.read_text(encoding="utf-8-sig")) if args.config else None
            result = cross_validate(args.run_id, args.data_dir, args.output_dir, args.folds, args.seed, config)
            print(json.dumps({"cv_id": result["cv_id"], "source_run_id": result["source_run_id"],
                              "development_samples": result["development_samples"],
                              "excluded_test_samples": result["excluded_test_samples"], "n_splits": result["n_splits"],
                              "selected_candidate": result["selected_candidate"], "pooled_scores": result["pooled_scores"],
                              "excluded_test_evaluated_by_cv": result["excluded_test_evaluated_by_cv"]}, ensure_ascii=False))
            return 0
        if args.command == "verify-cv":
            from car_price_ml.cross_validation import verify_cv_predictions
            print(json.dumps(verify_cv_predictions(args.cv_id, args.data_dir, args.output_dir), ensure_ascii=False))
            return 0
        if args.command == "split":
            from car_price_ml.splitting import save_split
            if not SAFE_ID.fullmatch(args.dataset_id):
                raise ValueError("Invalid dataset ID")
            result, path = save_split(args.data_dir / "ml" / args.dataset_id, args.data_dir, args.seed)
            print(json.dumps({"split_id": result["split_id"], "path": str(path),
                              "partition_sizes": {key: len(value) for key, value in result["partitions"].items()}}, ensure_ascii=False))
            return 0
        if args.command == "train":
            from car_price_ml.training import train as train_models
            result = train_models(args.dataset_id, args.data_dir, args.output_dir, args.seed,
                                  min_samples=3 if args.allow_small_data else 500,
                                  learning_rate=args.learning_rate, max_iterations=args.max_iterations, ridge=args.ridge,
                                  min_category_count=args.min_category_count, min_group_size=args.min_group_size,
                                  plots=not args.no_plots, tree_max_depth=args.tree_max_depth,
                                  tree_min_samples_leaf=args.tree_min_samples_leaf, usage_id=args.usage_id,
                                  review_id=args.review_id, split_id=args.split_id, include_knn=args.include_knn,
                                  knn_neighbors=args.knn_neighbors, tree_min_samples_split=args.tree_min_samples_split,
                                  tree_max_features=args.tree_max_features, include_forest=args.include_forest,
                                  forest_n_estimators=args.forest_n_estimators, forest_max_depth=args.forest_max_depth,
                                  forest_min_samples_leaf=args.forest_min_samples_leaf,
                                  forest_min_samples_split=args.forest_min_samples_split,
                                  forest_max_features=args.forest_max_features,
                                  tree_min_impurity_decrease=args.tree_min_impurity_decrease,
                                  forest_min_impurity_decrease=args.forest_min_impurity_decrease,
                                  knn_weights=args.knn_weights)
            print(json.dumps({"run_id": result["run_id"], "dataset_id": result["dataset_id"],
                              "partition_sizes": result["partition_sizes"], "selected_model": result["selected_model"],
                              "linear_converged": result["linear_converged"], "linear_iterations": result["linear_iterations"],
                              "ridge_converged": result["ridge_converged"], "ridge_iterations": result["ridge_iterations"],
                              "test_evaluated": result["test_evaluated"],
                              "validation": {name: scores["overall"] for name, scores in result["validation_scores"].items()}}, ensure_ascii=False))
            return 0
        if args.command == "evaluate":
            from car_price_ml.training import evaluate as evaluate_models
            if args.run_id.startswith("refit_"):
                raise ValueError("Evaluate refit runs with evaluate-holdout and a frozen independent holdout")
            result = evaluate_models(args.run_id, args.data_dir, args.output_dir, args.partition)
            print(json.dumps({"run_id": result["run_id"], "partition": result["partition"],
                              "scores": {name: values["overall"] for name, values in result["scores"].items()}}, ensure_ascii=False))
            return 0
        if args.command == "predict":
            from car_price_ml.prediction import predict as predict_price
            result = predict_price(args.run_id, json.loads(args.input.read_text(encoding="utf-8-sig")),
                                   args.output_dir, args.observed_at, args.model)
            print(json.dumps(result, ensure_ascii=False))
            return 0
        if args.command == "prepare-data":
            folder = prepare_data(args.data_dir, args.run_id)
        else:
            if not SAFE_ID.fullmatch(args.dataset_id):
                raise ValueError("Invalid dataset ID")
            folder = args.data_dir.resolve() / "ml" / args.dataset_id
        report = write_quality(folder)
        print(json.dumps({"dataset_id": report["dataset_id"], "path": str(folder),
                          "input": report["input_observations"], "accepted": report["accepted"],
                          "excluded": report["excluded"], "excluded_by_reason": report["excluded_by_reason"],
                          "review_flags": report["review_flags"]}, ensure_ascii=False))
        return 0
    except ModuleNotFoundError as exc:
        print(f"Error: {exc}. Install requirements-ml.txt for model commands.", file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
