"""Compare fixed tree depths on an existing Train/Validation split, without Test scoring."""
import argparse
import csv
import json
from pathlib import Path
import tempfile
import time

import numpy as np

from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.evaluation import regression_metrics, subgroup_metrics
from car_price_ml.models.serialization import model_from_payload, model_payload
from car_price_ml.models.tree import DecisionTreeRegressor
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run, targets
from car_price_ml.usage import check_usage

SOURCE_RUN = '20261211T154918_44c9e632'
DEPTHS = (4, 6, 8, 10, 12)
OUTPUT = Path('reports/tree_depth_comparison_20261212')
SAMPLES = Path('reports/visual_predictions_20261211/summary.json')


def tree_shape(node):
    if 'feature' not in node:
        return (1, 0, 1)
    left, right = tree_shape(node['left']), tree_shape(node['right'])
    return (1 + left[0] + right[0], 1 + max(left[1], right[1]), left[2] + right[2])


def uses_mileage(root, vector, names):
    node = root
    found = False
    while 'feature' in node:
        feature = node['feature']
        found |= names[feature] in ('mileage', 'mileage_per_year')
        node = node['left'] if vector[feature] <= node['threshold'] else node['right']
    return found


def price_band(value):
    return '<500 triệu' if value < 500_000_000 else '500 triệu–dưới 1 tỷ' if value < 1_000_000_000 else 'từ 1 tỷ'


def main(usage_id):
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    metadata, bundle, split = load_run(SOURCE_RUN)
    folder = Path('data/ml') / metadata['dataset_id']
    manifest = verify_dataset(folder)
    if manifest['fingerprint'] != metadata['dataset_fingerprint']:
        raise ValueError('Source dataset fingerprint mismatch')
    parts = partition_rows(read_rows(folder / 'observations.csv'), split)
    train, validation = parts['train'], parts['validation']
    usage = check_usage(usage_id, metadata['dataset_id'], 'development')
    protected = set(usage['blocked_groups'])
    if protected & {r['group_id'] for r in train + validation}:
        raise ValueError('Development rows overlap a historical or current Test group')
    if not {r['group_id'] for r in parts['test']}.issubset(protected):
        raise ValueError('Usage ledger does not protect every source Test group')

    state = bundle['preprocessing']
    preprocessor = Preprocessor(state['min_category_count'], state.get('input_policy')).fit(train)
    if preprocessor.to_dict() != state:
        raise ValueError('Train-only preprocessing does not reproduce the source run')
    x_train = preprocessor.transform(train)
    x_val = preprocessor.transform(validation)
    y_train, y_val = targets(train), targets(validation)
    examples = json.loads(SAMPLES.read_text(encoding='utf-8'))['results']
    index = {row['observation_id']: i for i, row in enumerate(validation)}
    if any(sample['observation_id'] not in index for sample in examples):
        raise ValueError('Examples must come from Validation')
    price_rows = [{'band': price_band(value)} for value in y_val]
    source_params = bundle['models']['decision_tree']['state']['params']
    if source_params['max_depth'] != 8:
        raise ValueError('Unexpected reference tree depth')
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.tree-depth-', dir=OUTPUT.parent) as temporary:
        staging = Path(temporary)
        (staging / 'models').mkdir()
        write_json(staging / 'preprocessing.json', preprocessor.to_dict())
        reports, sample_results, val_predictions = {}, [], []
        for depth in DEPTHS:
            started = time.perf_counter()
            model = DecisionTreeRegressor(**{**source_params, 'max_depth': depth}).fit(x_train, y_train / 1_000_000)
            pred_train, pred_val = model.predict(x_train) * 1_000_000, model.predict(x_val) * 1_000_000
            serialized = model_payload(model)
            write_json(staging / 'models' / f'depth_{depth}.json', serialized)
            restored = model_from_payload(json.loads((staging / 'models' / f'depth_{depth}.json').read_text(encoding='utf-8')))
            if not np.allclose(restored.predict(x_val) * 1_000_000, pred_val, rtol=1e-12, atol=1e-6):
                raise ValueError('Restored model predictions differ')
            if depth == 8:
                baseline = model_from_payload(bundle['models']['decision_tree']).predict(x_val) * 1_000_000
                if not np.allclose(baseline, pred_val, rtol=1e-12, atol=1e-6):
                    raise ValueError('Depth-8 model does not reproduce source run')
            nodes, actual_depth, leaves = tree_shape(model.root)
            used = [uses_mileage(model.root, row, state['feature_names']) for row in x_val]
            reports[str(depth)] = {'params': model.params, 'actual_depth': actual_depth, 'nodes': nodes,
                                   'leaves': leaves, 'train': regression_metrics(y_train, pred_train),
                                   'validation': regression_metrics(y_val, pred_val),
                                   'validation_distinct_predictions': len(set(pred_val)),
                                   'validation_paths_using_mileage': sum(used),
                                   'validation_by_brand': subgroup_metrics(validation, y_val, pred_val, 'brand'),
                                   'validation_by_price_band': subgroup_metrics(price_rows, y_val, pred_val, 'band'),
                                   'fit_and_scoring_seconds': time.perf_counter() - started}
            for sample in examples:
                i = index[sample['observation_id']]
                sample_results.append({'depth': depth, 'example': sample['example'], 'brand': sample['brand'],
                                       'model': sample['model'], 'year': sample['year'], 'mileage_km': sample['mileage_km'],
                                       'actual_vnd': float(y_val[i]), 'predicted_vnd': float(pred_val[i]),
                                       'abs_error_vnd': float(abs(pred_val[i] - y_val[i])),
                                       'path_uses_mileage': used[i], 'observation_id': sample['observation_id']})
            val_predictions.extend({'depth': depth, 'observation_id': row['observation_id'],
                                    'actual_vnd': float(actual), 'predicted_vnd': float(pred)}
                                   for row, actual, pred in zip(validation, y_val, pred_val))
            print(f'depth={depth} validation_mae_million={reports[str(depth)]["validation"]["mae_million_vnd"]:.3f}', flush=True)
        for filename, records in (('sample_predictions.csv', sample_results), ('validation_predictions.csv', val_predictions)):
            with (staging / filename).open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(records[0]))
                writer.writeheader()
                writer.writerows(records)
        write_json(staging / 'metrics.json', reports)
        best = min(DEPTHS, key=lambda depth: (reports[str(depth)]['validation']['mae_vnd'], depth))
        import matplotlib
        matplotlib.use('Agg')
        from matplotlib import pyplot as plt
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        for label, partition in (('Train', 'train'), ('Validation', 'validation')):
            ax.plot(DEPTHS, [reports[str(d)][partition]['mae_million_vnd'] for d in DEPTHS], marker='o', label=label)
        ax.set(xlabel='Maximum tree depth', ylabel='MAE (million VND)', title='Decision Tree: Train and Validation MAE', xticks=DEPTHS)
        ax.grid(alpha=0.25)
        ax.legend()
        fig.tight_layout()
        fig.savefig(staging / 'depth_mae.png', dpi=150)
        plt.close(fig)
        summary = {'source_run': SOURCE_RUN, 'source_model_sha256': metadata['model_sha256'],
                   'source_split_sha256': metadata['split_sha256'], 'dataset_id': metadata['dataset_id'],
                   'dataset_fingerprint': manifest['fingerprint'], 'usage_id': usage_id,
                   'train_samples': len(train), 'validation_samples': len(validation), 'test_samples_reserved': len(parts['test']),
                   'depths': list(DEPTHS), 'selected_depth_by_validation_mae': best,
                   'uses_test_targets_or_predictions': False, 'test_previously_exposed_as_development': True,
                   'preprocessing_fit': 'Train only; reproduced source bundle',
                   'selection_caveat': 'Validation has prior exposure and was used to select depths; evaluate the fixed final model on fresh independent data.',
                   'numpy_version': np.__version__, 'script_sha256': sha256_file(Path(__file__)),
                   'artifacts': {path.relative_to(staging).as_posix(): sha256_file(path)
                                 for path in sorted(staging.rglob('*')) if path.is_file()}}
        write_json(staging / 'summary.json', summary)
        staging.rename(OUTPUT)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--usage-id', required=True)
    main(parser.parse_args().usage_id)
