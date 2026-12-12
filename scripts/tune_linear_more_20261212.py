"""Continue the fixed-split log-price linear experiment at 6,000 steps."""
from pathlib import Path

from scripts import tune_linear_20261212 as experiment

experiment.OUT = Path('reports/linear_tuning_more_20261212')
experiment.CASES = (
    ('log_ridge0001_steps6000', 'log', 0.001, 6000),
    ('log_ridge00001_steps6000', 'log', 0.0001, 6000),
    ('log_ridge0_steps6000', 'log', 0.0, 6000),
)

if __name__ == '__main__':
    experiment.main()
