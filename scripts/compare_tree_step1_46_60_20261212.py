"""Compare consecutive tree depths until a fixed Validation stopping rule is met."""
import argparse
import contextlib
import csv
import io
import json
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from scripts import compare_tree_depths_20261212 as comparison

BASE = Path('reports/tree_depth_step1_46_60_20261212')
REFERENCE = Path('reports/tree_depth_step1_31_45_20261212/depth_45')
START, LIMIT, PATIENCE = 46, 60, 3
MIN_IMPROVEMENT_VND = 100_000


def main(usage_id):
    ref_summary = json.loads((REFERENCE / 'summary.json').read_text(encoding='utf-8'))
    if sha256_file(REFERENCE / 'metrics.json') != ref_summary['artifacts']['metrics.json']:
        raise ValueError('Reference metrics hash mismatch')
    ref = json.loads((REFERENCE / 'metrics.json').read_text(encoding='utf-8'))['45']
    BASE.mkdir(parents=True, exist_ok=True)
    progress_path = BASE / 'progress.json'
    if progress_path.exists():
        progress = json.loads(progress_path.read_text(encoding='utf-8'))
        if (progress['usage_id'] != usage_id or progress['wrapper_sha256'] != sha256_file(Path(__file__)) or
                progress['engine_sha256'] != sha256_file(Path(comparison.__file__)) or
                progress['reference_metrics_sha256'] != sha256_file(REFERENCE / 'metrics.json')):
            raise ValueError('Existing progress was created with different inputs or code')
        for depth in progress['completed']:
            folder = BASE / f'depth_{depth}'
            summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
            if (summary['usage_id'] != usage_id or summary['depths'] != [depth] or
                    any(sha256_file(folder / name) != digest for name, digest in summary['artifacts'].items())):
                raise ValueError('Saved depth result differs from its manifest')
    else:
        progress = {'usage_id': usage_id, 'wrapper_sha256': sha256_file(Path(__file__)),
                    'engine_sha256': sha256_file(Path(comparison.__file__)),
                    'reference_metrics_sha256': sha256_file(REFERENCE / 'metrics.json'),
                    'completed': [], 'min_improvement_vnd': MIN_IMPROVEMENT_VND, 'patience': PATIENCE,
                    'start': START, 'limit': LIMIT, 'stop_reason': None}
        write_json(progress_path, progress)
    metrics = {45: ref}
    best = ref['validation']['mae_vnd']
    stale = 0
    for depth in progress['completed']:
        result = json.loads((BASE / f'depth_{depth}' / 'metrics.json').read_text(encoding='utf-8'))[str(depth)]
        metrics[depth] = result
        if result['validation']['mae_vnd'] < best - MIN_IMPROVEMENT_VND:
            best, stale = result['validation']['mae_vnd'], 0
        else:
            stale += 1
    for depth in range(START + len(progress['completed']), LIMIT + 1):
        if stale >= PATIENCE:
            break
        comparison.DEPTHS = (depth,)
        comparison.OUTPUT = BASE / f'depth_{depth}'
        if comparison.OUTPUT.exists():
            raise FileExistsError('Unrecorded output needs manual inspection: ' + str(comparison.OUTPUT))
        with contextlib.redirect_stdout(io.StringIO()):
            comparison.main(usage_id)
        item = json.loads((comparison.OUTPUT / 'metrics.json').read_text(encoding='utf-8'))[str(depth)]
        metrics[depth] = item
        value = item['validation']['mae_vnd']
        if value < best - MIN_IMPROVEMENT_VND:
            best, stale = value, 0
        else:
            stale += 1
        progress['completed'].append(depth)
        progress['consecutive_without_100k_improvement'] = stale
        write_json(progress_path, progress)
        print(f"depth={depth} train_mae_million={item['train']['mae_million_vnd']:.3f} "
              f"validation_mae_million={value/1_000_000:.3f} no_improvement={stale}", flush=True)
    progress['stop_reason'] = ('three_depths_without_100k_improvement' if stale >= PATIENCE else 'depth_limit_60')
    progress['best_depth'] = min(metrics, key=lambda d: (metrics[d]['validation']['mae_vnd'], d))
    write_json(progress_path, progress)
    columns = ('depth', 'train_mae_million_vnd', 'validation_mae_million_vnd', 'validation_rmse_million_vnd',
               'validation_r2', 'validation_paths_using_mileage', 'leaves')
    with (BASE / 'metrics.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for depth, item in sorted(metrics.items()):
            writer.writerow({'depth': depth, 'train_mae_million_vnd': item['train']['mae_million_vnd'],
                             'validation_mae_million_vnd': item['validation']['mae_million_vnd'],
                             'validation_rmse_million_vnd': item['validation']['rmse_million_vnd'],
                             'validation_r2': item['validation']['r2'],
                             'validation_paths_using_mileage': item['validation_paths_using_mileage'],
                             'leaves': item['leaves']})
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    depths = sorted(metrics)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for partition in ('train', 'validation'):
        ax.plot(depths, [metrics[d][partition]['mae_million_vnd'] for d in depths], marker='o', label=partition.title())
    ax.set(xlabel='Maximum tree depth', ylabel='MAE (million VND)', title='Decision Tree: consecutive depths', xticks=depths)
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(BASE / 'depth_mae.png', dpi=150)
    plt.close(fig)
    print(json.dumps({'completed': progress['completed'], 'best_depth': progress['best_depth'],
                      'stop_reason': progress['stop_reason'], 'output': str(BASE)}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--usage-id', required=True)
    main(parser.parse_args().usage_id)
