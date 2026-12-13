"""Refresh the depth-sweep report while its progress file changes."""
import json
from pathlib import Path
import time

from scripts.report_forest_exact_depths_20261213 import main as update_report

PROGRESS = Path('reports/forest_exact_depths_50_99_20261213/progress.json')
INTERVAL_SECONDS = 30
MAX_IDLE_SECONDS = 900


def main():
    last_modified, last_change = None, time.monotonic()
    while PROGRESS.is_file():
        modified = PROGRESS.stat().st_mtime_ns
        if modified != last_modified:
            last_modified, last_change = modified, time.monotonic()
            status = json.loads(PROGRESS.read_text(encoding='utf-8'))['status']
            update_report()
            if status in ('complete', 'failed'):
                return
        elif time.monotonic() - last_change > MAX_IDLE_SECONDS:
            return
        time.sleep(INTERVAL_SECONDS)


if __name__ == '__main__':
    main()
