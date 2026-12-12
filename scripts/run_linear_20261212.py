"""Reproduce the existing linear model on the fixed development split."""
import csv
import json
from pathlib import Path

import numpy as np

from car_price_ml.data import verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.linear import LinearRegression
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, targets
from car_price_ml.usage import check_usage

RUN = '20261211T154918_44c9e632'
USAGE = 'usage-2c892337d07702bd'
OUT = Path('reports/linear_regression_20261212')


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    metadata, bundle, split = load_run(RUN)
    folder = Path('data/ml') / metadata['dataset_id']
    manifest = verify_dataset(folder)
    if manifest['fingerprint'] != metadata['dataset_fingerprint']:
        raise ValueError('Dataset fingerprint differs from source run')
    parts = partition_rows(read_rows(folder / 'observations.csv'), split)
    train, validation = parts['train'], parts['validation']
    protected = set(check_usage(USAGE, metadata['dataset_id'], 'development')['blocked_groups'])
    if protected & {r['group_id'] for r in train + validation}:
        raise ValueError('Train/Validation contains a protected group')
    if not {r['group_id'] for r in parts['test']}.issubset(protected):
        raise ValueError('Source Test groups are not all protected')
    state = bundle['preprocessing']
    prep = Preprocessor(state['min_category_count'], state.get('input_policy')).fit(train)
    if prep.to_dict() != state:
        raise ValueError('Preprocessing does not match the original run')
    x_train, x_val = prep.transform(train), prep.transform(validation)
    y_train, y_val = targets(train), targets(validation)
    params = bundle['models']['linear_regression']['state']['params']
    model = LinearRegression(**params).fit(x_train, y_train / 1_000_000)
    train_pred = model.predict(x_train) * 1_000_000
    val_pred = model.predict(x_val) * 1_000_000
    old_pred = model_from_payload(bundle['models']['linear_regression']).predict(x_val) * 1_000_000
    if not np.allclose(val_pred, old_pred, rtol=1e-10, atol=1e-4):
        raise ValueError('Predictions differ from the original model')
    OUT.mkdir(parents=True)
    write_json(OUT / 'model.json', model_payload(model))
    write_json(OUT / 'preprocessing.json', prep.to_dict())
    restored = model_from_payload(json.loads((OUT / 'model.json').read_text(encoding='utf-8')))
    if not np.allclose(restored.predict(x_val) * 1_000_000, val_pred, rtol=1e-12, atol=1e-6):
        raise ValueError('Reloaded model predictions differ')
    with (OUT / 'validation_predictions.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['observation_id', 'brand', 'model', 'year', 'mileage', 'actual_vnd', 'predicted_vnd'])
        for row, actual, predicted in zip(validation, y_val, val_pred):
            writer.writerow([row['observation_id'], row['brand'], row['model'], row['year'], row['mileage'], actual, predicted])
    summary = {'source_run': RUN, 'dataset_id': metadata['dataset_id'], 'dataset_fingerprint': manifest['fingerprint'],
               'usage_id': USAGE, 'train_samples': len(train), 'validation_samples': len(validation),
               'test_samples_not_scored': len(parts['test']), 'parameters': params,
               'train': regression_metrics(y_train, train_pred), 'validation': regression_metrics(y_val, val_pred),
               'validation_nonpositive_predictions': int(np.sum(val_pred <= 0)),
               'iterations': model.n_iterations, 'converged': model.converged,
               'initial_loss': model.loss_history[0], 'final_loss': model.loss_history[-1],
               'preprocessing_fit': 'train only; matches source run',
               'reference_predictions_match': True, 'saved_model_predictions_match': True,
               'caveat': 'Validation has been used for model selection. Retrospective Test is not independent.'}
    write_json(OUT / 'summary.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
