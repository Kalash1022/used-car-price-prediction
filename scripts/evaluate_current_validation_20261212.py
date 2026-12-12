"""Compare saved models on their previously used Validation split, without Test."""
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

from car_price_ml.data import sha256_file, write_json
from car_price_ml.evaluation import regression_metrics
from car_price_ml.models.serialization import model_from_payload
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.training import load_run, predictions, targets
from car_price_ml.usage import assert_not_reserved

RUN = '20261211T154918_44c9e632'
PARTITION = Path('data/partitions/group-3a65f6f44dbb8282-retrospective-v3')
LINEAR = Path('reports/linear_tuning_rates_20261212')
TREE = Path('reports/tree_depth_step1_46_60_20261212/depth_49')
OUT = Path('reports/model_assessment_20261212')


def diagnostics(actual, estimated):
    errors = estimated - actual
    absolute = np.abs(errors)
    result = regression_metrics(actual, estimated)
    result.update({'median_ae_million_vnd': float(np.median(absolute) / 1e6),
                   'p90_ae_million_vnd': float(np.quantile(absolute, 0.9) / 1e6),
                   'mean_signed_error_million_vnd': float(np.mean(errors) / 1e6),
                   'median_absolute_percentage_error': float(np.median(absolute / actual) * 100),
                   'underestimated_count': int(np.sum(errors < 0)),
                   'within_10_percent': int(np.sum(absolute / actual <= 0.10)),
                   'within_20_percent': int(np.sum(absolute / actual <= 0.20))})
    return result


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    metadata, bundle, split = load_run(RUN)
    export = json.loads((PARTITION / 'manifest.json').read_text(encoding='utf-8'))
    if (export['dataset_id'] != metadata['dataset_id'] or export['split_id'] != split['split_id']
            or sha256_file(PARTITION / 'validation.csv') != export['artifacts']['validation.csv']):
        raise ValueError('Validation export does not match the source dataset/split/hash')
    rows = read_rows(PARTITION / 'validation.csv')
    if len(rows) != len(set(row['observation_id'] for row in rows)):
        raise ValueError('Duplicate Validation IDs')
    if {r['observation_id'] for r in rows} != set(split['partitions']['validation']):
        raise ValueError('Validation IDs do not match the source split')
    assert_not_reserved(rows)
    actual = targets(rows)
    reference = predictions(bundle, rows)
    linear_summary = json.loads((LINEAR / 'summary.json').read_text(encoding='utf-8'))
    tree_summary = json.loads((TREE / 'summary.json').read_text(encoding='utf-8'))
    if linear_summary['dataset_fingerprint'] != metadata['dataset_fingerprint'] or tree_summary['dataset_fingerprint'] != metadata['dataset_fingerprint']:
        raise ValueError('Compared models do not use the same source dataset')
    tree_model = TREE / 'models/depth_49.json'
    if sha256_file(tree_model) != tree_summary['artifacts']['models/depth_49.json']:
        raise ValueError('Tree artifact hash mismatch')
    for path, expected in ((TREE / 'preprocessing.json', tree_summary['artifacts']['preprocessing.json']),
                           (LINEAR / 'preprocessing.json', None)):
        if expected and sha256_file(path) != expected:
            raise ValueError('Preprocessing artifact hash mismatch')
        if json.loads(path.read_text(encoding='utf-8')) != bundle['preprocessing']:
            raise ValueError('Compared model preprocessing differs from reference')
    matrix = Preprocessor.from_dict(bundle['preprocessing']).transform(rows)
    linear_file = LINEAR / 'log_lr012_ridge0_steps12000.json'
    linear = json.loads(linear_file.read_text(encoding='utf-8'))
    if linear['target_transform'] != 'log' or linear['target_units'] != 'million_vnd':
        raise ValueError('Unexpected linear target transform')
    reference['linear_log_lr012'] = np.exp(model_from_payload(linear['model']).predict(matrix)) * 1e6
    reference['tree_depth49'] = model_from_payload(json.loads(tree_model.read_text(encoding='utf-8'))).predict(matrix) * 1e6
    for name, file, target_column in (
        ('linear_log_lr012', LINEAR / 'log_lr012_ridge0_steps12000_validation.csv', 'predicted_vnd'),
        ('tree_depth49', TREE / 'validation_predictions.csv', 'predicted_vnd')):
        prior = {row['observation_id']: row for row in read_rows(file)}
        if set(prior) != {row['observation_id'] for row in rows}:
            raise ValueError('Saved prediction IDs differ for ' + name)
        expected = np.array([float(prior[row['observation_id']][target_column]) for row in rows])
        if not np.allclose(reference[name], expected, rtol=1e-12, atol=1e-5):
            raise ValueError('Recomputed Validation predictions differ for ' + name)
    names = ('global_median', 'grouped_median', 'linear_regression', 'decision_tree',
             'linear_log_lr012', 'tree_depth49')
    overall = {name: diagnostics(actual, reference[name]) for name in names}
    bands = {'under_500m': actual < 500e6, '500m_to_under_1b': (actual >= 500e6) & (actual < 1e9),
             '1b_or_above': actual >= 1e9}
    by_price = {name: {band: diagnostics(actual[mask], reference[name][mask]) for band, mask in bands.items()}
                for name in ('linear_log_lr012', 'tree_depth49')}
    missing_mileage = np.array([not (r.get('mileage') or '').strip() for r in rows])
    by_mileage = {name: {label: diagnostics(actual[mask], reference[name][mask])
                         for label, mask in (('missing', missing_mileage), ('present', ~missing_mileage))}
                  for name in ('linear_log_lr012', 'tree_depth49')}
    brands = Counter(r['brand'] or '(unknown)' for r in rows)
    by_brand = {}
    for brand, count in brands.items():
        if count >= 50:
            mask = np.array([(r['brand'] or '(unknown)') == brand for r in rows])
            by_brand[brand] = {name: diagnostics(actual[mask], reference[name][mask]) for name in ('linear_log_lr012', 'tree_depth49')}
    OUT.mkdir(parents=True)
    summary = {'dataset_id': metadata['dataset_id'], 'split_id': split['split_id'], 'source_run': RUN,
               'samples': len(rows), 'partition': 'validation', 'overall': overall, 'by_price_band': by_price,
               'by_mileage_missing': by_mileage, 'by_brand_minimum_50': by_brand,
               'input_sha256': {'validation': sha256_file(PARTITION / 'validation.csv'),
                                'linear_model': sha256_file(linear_file), 'tree_model': sha256_file(tree_model)},
               'test_used': False, 'reserved_candidates_checked': True,
               'limits': ['Validation has been repeatedly used for selection and tuning.',
                          'Historical Test has prior development exposure; new independent Test not scored.',
                          'Prices are listing prices; prediction errors are not transaction-price errors.',
                          'Comparisons use the same Validation rows but do not prove future generalization.']}
    write_json(OUT / 'summary.json', summary)
    with (OUT / 'by_price_band.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['model', 'price_band', 'n', 'mae_million_vnd', 'rmse_million_vnd', 'median_ae_million_vnd',
                         'mean_signed_error_million_vnd', 'within_20_percent'])
        for name, groups in by_price.items():
            for band, metric in groups.items():
                writer.writerow([name, band, metric['n_samples'], metric['mae_million_vnd'], metric['rmse_million_vnd'],
                                 metric['median_ae_million_vnd'], metric['mean_signed_error_million_vnd'], metric['within_20_percent']])
    print(json.dumps({'samples': len(rows), 'overall': {name: {k: v for k, v in metrics.items() if k in
          ('mae_million_vnd', 'rmse_million_vnd', 'r2', 'median_ae_million_vnd', 'p90_ae_million_vnd',
           'median_absolute_percentage_error', 'within_20_percent')} for name, metrics in overall.items()},
          'by_price_band': by_price, 'by_mileage_missing': by_mileage}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
