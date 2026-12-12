"""Check unseen ledger identities against dataset rows that may lack group IDs."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from car_price_ml.data import sha256_file, write_json

ROOT = Path('D:/DATA/data')
OUT = Path('reports/data_availability_audit_20261212/exclusion_review_v2.json')
LEDGER = Path('data/reviews/usage-2c892337d07702bd/groups.json')


def keys(path, keep=None, reasons=False):
    with path.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            key = (row.get('source', '').strip().lower(), row.get('listing_id', '').strip())
            if all(key) and (keep is None or key in keep):
                yield key, row.get('reasons', '') if reasons else ''


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    csv.field_size_limit(min(sys.maxsize, 2**31-1))
    ledger = json.loads(LEDGER.read_text(encoding='utf-8'))
    known = {(e['source'].strip().lower(), e['listing_id'].strip()) for e in ledger
             if e.get('source') and e.get('listing_id')}
    raw_unknown = {key for key, _ in keys(ROOT / 'raw/all_sources.csv') if key not in known}
    accepted_unknown = set()
    for folder in sorted((ROOT / 'datasets').iterdir()):
        path = folder / 'observations.csv'
        if path.is_file() and (folder / 'manifest.json').is_file():
            accepted_unknown.update(key for key, _ in keys(path) if key not in known)
    target = raw_unknown | accepted_unknown
    local_observed, local_excluded, files = set(), set(), []
    for folder in sorted(Path('data/ml').iterdir()):
        if not folder.is_dir() or folder.name.startswith('.'):
            continue
        manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
        for name, accumulator in (('observations.csv', local_observed), ('excluded.csv', local_excluded)):
            path = folder / name
            digest = sha256_file(path)
            if digest != manifest['artifacts'][name]:
                raise ValueError('ML dataset file hash mismatch: ' + str(path))
            matches = {key for key, _ in keys(path, target)}
            accumulator.update(matches)
            if matches:
                files.append({'path': str(path), 'sha256': digest, 'matches': len(matches)})
    excluded_file = ROOT / 'datasets/used-cars-v1-cefc90b244c173b6/excluded.csv'
    excluded_manifest = json.loads((excluded_file.parent / 'manifest.json').read_text(encoding='utf-8'))
    excluded_hash = sha256_file(excluded_file)
    if excluded_hash != excluded_manifest['artifacts']['excluded.csv']:
        raise ValueError('DATA excluded file hash mismatch')
    excluded, reason_counts, accepted_reason_counts, combos = set(), Counter(), Counter(), Counter()
    for key, reason_text in keys(excluded_file, target, reasons=True):
        excluded.add(key)
        try:
            reasons = json.loads(reason_text)
            if not isinstance(reasons, list):
                reasons = [str(reasons)]
        except (ValueError, TypeError):
            reasons = [reason_text or '(missing)']
        combos[' + '.join(sorted(str(r) for r in set(reasons)))] += 1
        for reason in set(reasons):
            reason_counts[str(reason)] += 1
            if key in accepted_unknown:
                accepted_reason_counts[str(reason)] += 1
    def coverage(pool):
        return {'unknown_to_ledger': len(pool), 'matched_local_observations': len(pool & local_observed),
                'matched_local_excluded': len(pool & local_excluded),
                'matched_DATA_cefc_excluded': len(pool & excluded),
                'not_found_in_any_of_these': len(pool - local_observed - local_excluded - excluded)}
    summary = {'ledger': str(LEDGER), 'raw_unknown': coverage(raw_unknown),
               'accepted_unknown': coverage(accepted_unknown),
               'DATA_cefc_excluded_sha256': excluded_hash, 'DATA_exclusion_reasons_for_target': dict(reason_counts),
               'DATA_exclusion_reason_combinations_for_target': dict(combos),
               'DATA_exclusion_reasons_for_unknown_accepted': dict(accepted_reason_counts),
               'matching_local_files': files,
               'limitations': ['Counts overlap between columns and reasons.',
                               'Matching uses source and listing_id only; a different ID may be the same vehicle.',
                               'Missing from the checked files does not prove clean history or eligibility.',
                               'No model evaluation was performed.']}
    write_json(OUT, summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
