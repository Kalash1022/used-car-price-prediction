"""Resume the existing exact sweep, retrying transient Windows write conflicts.

The model code and the sweep script are unchanged, preserving checkpoint hashes.
"""
import time

from car_price_ml.artifacts import atomic_json as original_atomic_json
from scripts import sweep_forest_exact_depths_20261213 as sweep


def retry_atomic_json(path, value):
    for attempt in range(20):
        try:
            return original_atomic_json(path, value)
        except PermissionError as exc:
            if getattr(exc, 'winerror', None) not in (5, 32, 33) or attempt == 19:
                raise
            time.sleep(0.25)


if __name__ == '__main__':
    sweep.atomic_json = retry_atomic_json
    sweep.main('usage-48747958e9235950', 2, True)
