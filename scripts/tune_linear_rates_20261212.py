"""Compare linear model settings on a fixed development split; never score Test."""
import csv
import json
import time
from pathlib import Path

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.linear import LinearRegression
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, targets
from car_price_ml.usage import assert_not_reserved, check_usage

RUN = '20261211T154918_44c9e632'
USAGE = 'usage-7bf66f6aea83b7af'
OUT = Path('reports/linear_tuning_rates_20261212')
CASES = (
    ('log_lr006_ridge0_steps12000', 'log', 0.0, 12000, 0.06),
    ('log_lr012_ridge0_steps12000', 'log', 0.0, 12000, 0.12),
)


def inverse(values, transform):
    return (np.exp(values) if transform == 'log' else values) * 1_000_000


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    metadata, bundle, split = load_run(RUN)
    folder = Path('data/ml') / metadata['dataset_id']
    manifest = verify_dataset(folder)
    if manifest['fingerprint'] != metadata['dataset_fingerprint']:
        raise ValueError('Dataset fingerprint mismatch')
    parts = partition_rows(read_rows(folder / 'observations.csv'), split)
    train, val = parts['train'], parts['validation']
    assert_not_reserved(train + val)
    protected = set(check_usage(USAGE, metadata['dataset_id'], 'development')['blocked_groups'])
    if protected & {r['group_id'] for r in train + val}:
        raise ValueError('Protected group in Train/Validation')
    if not {r['group_id'] for r in parts['test']}.issubset(protected):
        raise ValueError('Test groups are not fully protected')
    state = bundle['preprocessing']
    prep = Preprocessor(state['min_category_count'], state.get('input_policy')).fit(train)
    if prep.to_dict() != state:
        raise ValueError('Preprocessor does not reproduce reference run')
    x_train, x_val = prep.transform(train), prep.transform(val)
    y_train, y_val = targets(train), targets(val)
    if np.any(y_train <= 0):
        raise ValueError('Log target requires positive training prices')
    OUT.mkdir(parents=True)
    write_json(OUT / 'preprocessing.json', prep.to_dict())
    reports = {}
    for name, target, ridge, steps, learning_rate in CASES:
        start = time.perf_counter()
        params = {'learning_rate': learning_rate, 'max_iterations': steps, 'ridge': ridge, 'tolerance': 1e-6}
        target_train = np.log(y_train / 1_000_000) if target == 'log' else y_train / 1_000_000
        try:
            with np.errstate(over='raise', invalid='raise', divide='raise'):
                model = LinearRegression(**params).fit(x_train, target_train)
                pred_train, pred_val = inverse(model.predict(x_train), target), inverse(model.predict(x_val), target)
        except (FloatingPointError, ValueError) as exc:
            reports[name] = {'status': 'failed', 'params': params, 'error': str(exc),
                             'seconds': time.perf_counter() - start}
            write_json(OUT / 'progress.json', reports)
            print(f'{name}: failed: {exc}', flush=True)
            continue
        payload = model_payload(model)
        write_json(OUT / (name + '.json'), {'target_transform': target, 'target_units': 'million_vnd', 'model': payload})
        loaded = json.loads((OUT / (name + '.json')).read_text(encoding='utf-8'))
        restored = inverse(model_from_payload(loaded['model']).predict(x_val), loaded['target_transform'])
        if not np.allclose(restored, pred_val, rtol=1e-12, atol=1e-6):
            raise ValueError('Model reload predictions differ')
        with (OUT / (name + '_validation.csv')).open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['observation_id', 'actual_vnd', 'predicted_vnd'])
            writer.writerows((row['observation_id'], actual, pred) for row, actual, pred in zip(val, y_val, pred_val))
        bands = {}
        for label, mask in (('under_500m', y_val < 500_000_000),
                            ('500m_to_1b', (y_val >= 500_000_000) & (y_val < 1_000_000_000)),
                            ('1b_and_above', y_val >= 1_000_000_000)):
            bands[label] = regression_metrics(y_val[mask], pred_val[mask])
        reports[name] = {'status': 'complete', 'target_transform': target, 'params': params, 'iterations': model.n_iterations,
                         'converged': model.converged, 'initial_loss': model.loss_history[0],
                         'final_loss': model.loss_history[-1], 'train': regression_metrics(y_train, pred_train),
                         'validation': regression_metrics(y_val, pred_val), 'validation_price_bands': bands,
                         'reload_matches': True, 'seconds': time.perf_counter() - start}
        write_json(OUT / 'progress.json', reports)
        print(f"{name}: MAE={reports[name]['validation']['mae_million_vnd']:.3f} million VND, converged={model.converged}", flush=True)
    complete = [name for name, report in reports.items() if report['status'] == 'complete']
    best = min(complete, key=lambda name: reports[name]['validation']['mae_vnd']) if complete else None
    summary = {'source_run': RUN, 'dataset_id': metadata['dataset_id'], 'dataset_fingerprint': manifest['fingerprint'],
               'usage_id': USAGE, 'split_id': 'group-3a65f6f44dbb8282', 'train_samples': len(train),
               'validation_samples': len(val), 'test_samples_not_scored': len(parts['test']),
               'preprocessing_fit': 'Train only; matches original run', 'reserved_test_registry_checked': True,
               'best_by_validation_mae': best,
               'cases': reports, 'script_sha256': sha256_file(Path(__file__)),
               'caveat': 'Repeated use of Validation may bias selection. Retrospective Test is not independent; new holdout needed.'}
    write_json(OUT / 'summary.json', summary)
    print('BEST ' + str(best), flush=True)


if __name__ == '__main__':
    main()
