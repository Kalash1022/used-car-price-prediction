"""Repeat the frozen tree-depth comparison using odd maximum depths."""
import argparse
import json
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from scripts import compare_tree_depths_20261212 as comparison


def main(usage_id):
    comparison.DEPTHS = (5, 7, 9, 11, 13, 15)
    comparison.OUTPUT = Path('reports/tree_odd_depth_comparison_20261212')
    comparison.main(usage_id)
    summary_path = comparison.OUTPUT / 'summary.json'
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    summary['wrapper_script_sha256'] = sha256_file(Path(__file__))
    summary['comparison_engine_sha256'] = summary['script_sha256']
    write_json(summary_path, summary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--usage-id', required=True)
    main(parser.parse_args().usage_id)
