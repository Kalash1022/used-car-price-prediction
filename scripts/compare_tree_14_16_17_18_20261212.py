"""Compare additional tree depths using the frozen Train/Validation protocol."""
import argparse
import json
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from scripts import compare_tree_depths_20261212 as comparison


def main(usage_id):
    comparison.DEPTHS = (14, 16, 17, 18)
    comparison.OUTPUT = Path('reports/tree_depth_14_16_17_18_20261212')
    comparison.main(usage_id)
    path = comparison.OUTPUT / 'summary.json'
    summary = json.loads(path.read_text(encoding='utf-8'))
    summary['wrapper_script_sha256'] = sha256_file(Path(__file__))
    summary['comparison_engine_sha256'] = summary['script_sha256']
    write_json(path, summary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--usage-id', required=True)
    main(parser.parse_args().usage_id)
