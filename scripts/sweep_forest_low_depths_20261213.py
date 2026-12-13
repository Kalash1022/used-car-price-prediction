"""Evaluate independently fitted forest depths 1..48, with exact reuse.

If a depth-100 source tree has actual depth strictly less than the requested
limit, training never reaches the changed stop rule.  With identical data,
bootstrap, seed and implementation, that tree is exactly the same.  Other
trees are fitted anew.  Prediction-only artifacts are kept for resumption.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import traceback

import numpy as np

from car_price_ml.artifacts import atomic_json
from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, source_hash, targets
from car_price_ml.usage import assert_not_reserved, check_usage
from scripts.sweep_forest_100_20261213 import read_prediction, save_npy

OUTPUT = Path('reports/forest_exact_depths_1_48_20261213')
SOURCE = Path('reports/forest_depth100_20261213')
DEPTH80 = Path('reports/forest_depth80_refit_20261213')
PARAMS = {'max_features': 0.5, 'min_impurity_decrease': 0.0,
          'min_samples_leaf': 2, 'min_samples_split': 2}


def fit_prediction(depth, index, indices, seed):
    X = np.load(OUTPUT / 'train_features.npy', mmap_mode='r', allow_pickle=False)
    y = np.load(OUTPUT / 'train_targets.npy', mmap_mode='r', allow_pickle=False)
    val = np.load(OUTPUT / 'validation_features.npy', mmap_mode='r', allow_pickle=False)
    tree = DecisionTreeRegressor(max_depth=depth, seed=seed, **PARAMS).fit(X[indices], y[indices])
    pred = tree.predict(val)
    folder = OUTPUT / 'predictions' / f'depth_{depth:03}'
    folder.mkdir(parents=True, exist_ok=True)
    pred_path = folder / f'tree_{index:03}.npy'
    save_npy(pred_path, pred)
    atomic_json(folder / f'tree_{index:03}.json',
                {'depth': depth, 'index': index, 'seed': seed, 'prediction_sha256': sha256_file(pred_path)})
    return index


def read_fitted(depth, index, seed):
    folder = OUTPUT / 'predictions' / f'depth_{depth:03}'
    metadata = folder / f'tree_{index:03}.json'
    if not metadata.exists():
        return None
    state = json.loads(metadata.read_text(encoding='utf-8'))
    path = folder / f'tree_{index:03}.npy'
    if (state['depth'] != depth or state['index'] != index or state['seed'] != seed or
            state['prediction_sha256'] != sha256_file(path)):
        raise ValueError(f'Bad prediction artifact for depth {depth}, tree {index}')
    return np.load(path, allow_pickle=False)


def main(usage_id, workers, resume):
    if OUTPUT.exists() and not resume:
        raise FileExistsError(f'{OUTPUT}; use --resume')
    if resume and not OUTPUT.is_dir():
        raise FileNotFoundError(OUTPUT)
    OUTPUT.mkdir(parents=True, exist_ok=resume)
    (OUTPUT / 'results').mkdir(exist_ok=True)
    status = {'status': 'preflight', 'completed_depths': []}
    atomic_json(OUTPUT / 'progress.json', status)
    try:
        ref = json.loads((SOURCE / 'summary.json').read_text(encoding='utf-8'))
        d80 = json.loads((DEPTH80 / 'summary.json').read_text(encoding='utf-8'))
        metadata, bundle, split = load_run(ref['source_run'])
        folder = Path('data/ml') / metadata['dataset_id']
        dataset = verify_dataset(folder)
        if (dataset['fingerprint'] != ref['dataset_fingerprint'] or
                dataset['fingerprint'] != metadata['dataset_fingerprint'] or
                split['split_id'] != ref['split_id'] or source_hash() != ref['source_sha256'] or
                d80['dataset_fingerprint'] != dataset['fingerprint'] or d80['split_id'] != split['split_id']):
            raise ValueError('Dataset, split or implementation mismatch')
        parts = partition_rows(read_rows(folder / 'observations.csv'), split)
        train, val = parts['train'], parts['validation']
        assert_not_reserved(train + val)
        protected = set(check_usage(usage_id, metadata['dataset_id'], 'development')['blocked_groups'])
        if protected & {r['group_id'] for r in train + val}:
            raise ValueError('Protected group in Train/Validation')
        if not {r['group_id'] for r in parts['test']}.issubset(protected):
            raise ValueError('Source Test groups are not fully protected')
        state = bundle['preprocessing']
        prep = Preprocessor(state['min_category_count'], state.get('input_policy')).fit(train)
        if prep.to_dict() != state:
            raise ValueError('Train-only preprocessing mismatch')
        if ref['params'] != {'max_depth': 100, **PARAMS} or d80['params'] != {'max_depth': 80, **PARAMS}:
            raise ValueError('Reference forest parameters mismatch')
        identity = {'dataset_id': metadata['dataset_id'], 'dataset_fingerprint': dataset['fingerprint'],
                    'split_id': split['split_id'], 'source_sha256': source_hash(),
                    'source100_sha256': sha256_file(SOURCE / 'summary.json'),
                    'source80_sha256': sha256_file(DEPTH80 / 'summary.json'),
                    'script_sha256': sha256_file(Path(__file__)), 'params': PARAMS, 'seed': ref['seed']}
        identity_path = OUTPUT / 'identity.json'
        if identity_path.exists() and json.loads(identity_path.read_text(encoding='utf-8')) != identity:
            raise ValueError('Resume identity mismatch')
        atomic_json(identity_path, identity)
        X, Xval = prep.transform(train), prep.transform(val)
        actual = targets(val)
        for filename, array in (('train_features.npy', X), ('train_targets.npy', targets(train)/1e6),
                                ('validation_features.npy', Xval)):
            save_npy(OUTPUT / filename, array)
        write_json(OUTPUT / 'preprocessing.json', prep.to_dict())
        rng = np.random.default_rng(ref['seed'])
        tasks, original_predictions, depth80_predictions, source_depths = [], [], [], []
        for index in range(1, 101):
            indices = rng.integers(0, len(X), size=len(X))
            seed = int(rng.integers(0, np.iinfo(np.int32).max))
            tasks.append((index, indices, seed))
            pred = read_prediction(SOURCE, index, seed)
            pred80 = read_prediction(DEPTH80, index, seed)
            if pred is None or pred80 is None or pred.shape != actual.shape or pred80.shape != actual.shape:
                raise ValueError(f'Missing reference prediction {index}')
            original_predictions.append(pred)
            depth80_predictions.append(pred80)
            payload = json.loads((SOURCE / 'trees' / f'tree_{index:03}.json').read_text(encoding='utf-8'))
            if payload['kind'] != 'decision_tree' or payload['state']['params']['seed'] != seed:
                raise ValueError('Source tree identity mismatch')
            stack, maximum = [(payload['state']['root'], 0)], 0
            while stack:
                node, d = stack.pop()
                maximum = max(maximum, d)
                if 'feature' in node:
                    stack.extend(((node['left'], d + 1), (node['right'], d + 1)))
            source_depths.append(maximum)
        train_count, val_count = len(train), len(val)
        del X, Xval, train, val, parts, bundle
        completed = []
        print(f'Preflight OK; source trees max actual depth={max(source_depths)}; exact depths 48..1', flush=True)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for depth in range(48, 0, -1):
                running = np.zeros(val_count, dtype=np.float64)
                scores, reused, newly_fitted = {}, 0, 0
                for start in range(0, 100, workers):
                    batch, futures = tasks[start:start+workers], []
                    for index, indices, seed in batch:
                        if depth == 80 or source_depths[index-1] < depth:
                            continue
                        if read_fitted(depth, index, seed) is None:
                            futures.append(pool.submit(fit_prediction, depth, index, indices, seed))
                    for future in futures:
                        future.result()
                    for index, _, seed in batch:
                        if depth == 80:
                            pred = depth80_predictions[index-1]
                            reused += 1
                        elif source_depths[index-1] < depth:
                            pred = original_predictions[index-1]
                            reused += 1
                        else:
                            pred = read_fitted(depth, index, seed)
                            newly_fitted += 1
                        if pred is None or pred.shape != actual.shape or not np.isfinite(pred).all():
                            raise ValueError(f'Invalid prediction at depth {depth} tree {index}')
                        running += pred
                        scores[str(index)] = regression_metrics(actual, running * (1e6 / index))
                        if depth == 80:
                            expected = d80['validation_scores'][str(index)]['mae_vnd']
                            if not np.isclose(scores[str(index)]['mae_vnd'], expected, rtol=1e-12, atol=1e-5):
                                raise ValueError('Depth-80 prefix mismatch')
                        if depth > max(source_depths):
                            expected = ref['validation_scores'][str(index)]['mae_vnd']
                            if not np.isclose(scores[str(index)]['mae_vnd'], expected, rtol=1e-12, atol=1e-5):
                                raise ValueError('Depth-100 prefix mismatch')
                        status.update(status='fitting', completed_depths=completed, current_depth=depth,
                                      completed_trees=index, reused_trees=reused, fitted_trees=newly_fitted)
                        atomic_json(OUTPUT / 'progress.json', status)
                best = min(range(1, 101), key=lambda n: (scores[str(n)]['mae_vnd'], n))
                result = {'depth': depth, 'best_trees': best, 'validation_scores': scores,
                          'reused_trees': reused, 'fitted_trees': newly_fitted,
                          'depth80_reference': depth == 80, 'test_scored': False}
                atomic_json(OUTPUT / 'results' / f'depth_{depth:03}.json', result)
                completed.append(depth)
                status.update(completed_depths=completed, latest_depth=depth, best_trees=best,
                              best_mae_million=scores[str(best)]['mae_million_vnd'])
                atomic_json(OUTPUT / 'progress.json', status)
                print(f'depth={depth}: best trees={best}, MAE={scores[str(best)]["mae_million_vnd"]:.3f}, '
                      f'reused={reused}, fitted={newly_fitted}', flush=True)
        summary = {**identity, 'usage_id': usage_id, 'train_samples': train_count,
                   'validation_samples': val_count, 'depths': sorted(completed), 'test_scored': False,
                   'source_actual_depths': source_depths,
                   'caveat': 'Validation repeatedly used; selected performance is not independent.'}
        atomic_json(OUTPUT / 'summary.json', summary)
        status.update(status='complete')
        atomic_json(OUTPUT / 'progress.json', status)
    except Exception as exc:
        status.update(status='failed', error=str(exc), traceback=traceback.format_exc())
        atomic_json(OUTPUT / 'progress.json', status)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--usage-id', required=True)
    parser.add_argument('--workers', type=int, choices=(1, 2), default=2)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    main(args.usage_id, args.workers, args.resume)
