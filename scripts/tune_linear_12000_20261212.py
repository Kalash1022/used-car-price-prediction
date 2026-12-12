"""Continue the log-price experiment on the fixed development split."""
import json
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run
from car_price_ml.usage import assert_not_reserved
from scripts import tune_linear_20261212 as experiment

experiment.OUT = Path('reports/linear_tuning_12000_20261212')
experiment.USAGE = 'usage-7bf66f6aea83b7af'
experiment.CASES = (
    ('log_ridge0_steps12000', 'log', 0.0, 12000),
    ('log_ridge00001_steps12000', 'log', 0.0001, 12000),
)


def main():
    metadata, _, split = load_run(experiment.RUN)
    rows = read_rows(Path('data/ml') / metadata['dataset_id'] / 'observations.csv')
    parts = partition_rows(rows, split)
    assert_not_reserved(parts['train'] + parts['validation'])
    experiment.main()
    path = experiment.OUT / 'summary.json'
    result = json.loads(path.read_text(encoding='utf-8'))
    result['wrapper_script_sha256'] = sha256_file(Path(__file__))
    result['reserved_test_registry_checked'] = True
    write_json(path, result)


if __name__ == '__main__':
    main()
