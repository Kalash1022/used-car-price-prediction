"""Read-only inventory of DATA listing identities against recorded ML usage."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from car_price_ml.usage import check_usage

SOURCE = Path('D:/DATA/data')
LEDGER = Path('data/reviews/usage-2c892337d07702bd')
OUT = Path('reports/data_availability_audit_20261212')
DATASET = 'used-cars-v1-d35c47b5b4f3a7ac'
PRIORITY = ('train', 'validation', 'development', 'test_exposed', 'test_reserved',
            'known_before_holdout', 'seen_accepted', 'seen_excluded')


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    ledger_manifest = json.loads((LEDGER / 'manifest.json').read_text(encoding='utf-8'))
    if sha256_file(LEDGER / 'groups.json') != ledger_manifest['artifacts']['groups.json']:
        raise ValueError('Usage ledger groups hash mismatch')
    usage = check_usage(LEDGER.name, DATASET, 'development')
    ledger = json.loads((LEDGER / 'groups.json').read_text(encoding='utf-8'))
    known = {}
    for entry in ledger:
        if entry.get('source') and entry.get('listing_id'):
            key = (entry['source'].strip().lower(), entry['listing_id'].strip())
            known.setdefault(key, set()).update(m['role'] for m in entry['memberships'])
    candidates = set()
    input_records = []

    def scan(path, kind, expected_hash=None):
        before = path.stat()
        digest = sha256_file(path)
        counts, identities, unknown = Counter(), set(), set()
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            if not {'source', 'listing_id'} <= set(reader.fieldnames or []):
                raise ValueError('Missing listing identity in ' + str(path))
            for row in reader:
                counts['rows'] += 1
                source, listing = row.get('source', '').strip().lower(), row.get('listing_id', '').strip()
                if not source or not listing:
                    counts['missing_source_or_listing_id'] += 1
                    continue
                key = (source, listing)
                identities.add(key)
                roles = known.get(key)
                if roles is None:
                    unknown.add(key)
                    counts['unknown_rows'] += 1
                    counts['unknown_source_' + source] += 1
                    if kind == 'accepted_dataset':
                        candidates.add(key)
                else:
                    counts['known_rows'] += 1
                    for role in roles:
                        counts['role_rows_' + role] += 1
                    counts['primary_role_rows_' + next((r for r in PRIORITY if r in roles), 'other')] += 1
        after = path.stat()
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError('Input changed while scanning: ' + str(path))
        input_records.append({'path': str(path), 'kind': kind, 'sha256': digest,
                              'expected_manifest_sha256': expected_hash,
                              'matches_manifest': None if expected_hash is None else digest == expected_hash,
                              'bytes': before.st_size, 'rows': counts['rows'], 'unique_identities': len(identities),
                              'known_unique_identities': len(identities - unknown), 'unknown_unique_identities': len(unknown),
                              'counts': dict(sorted(counts.items()))})

    for folder in sorted((SOURCE / 'datasets').iterdir()):
        path, manifest_path = folder / 'observations.csv', folder / 'manifest.json'
        if folder.is_dir() and path.is_file() and manifest_path.is_file():
            manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
            scan(path, 'accepted_dataset', manifest.get('artifacts', {}).get('observations.csv'))
    for path in sorted((SOURCE / 'processed').glob('*.csv')):
        with path.open(encoding='utf-8-sig', newline='') as f:
            fields = set(next(csv.reader(f), []))
        if {'source', 'listing_id'} <= fields:
            scan(path, 'processed')
    path = SOURCE / 'raw' / 'all_sources.csv'
    if path.is_file():
        scan(path, 'raw_consolidated')
    summary = {'scope': 'All dataset observations.csv with manifest; processed root CSVs having source/listing_id; raw/all_sources.csv. Response bodies, archived inputs, EDA reports and other paths were not scanned.',
               'comparison': 'Exact lowercased source and stripped listing_id against the recorded usage ledger; no price values, predictions, or model metrics inspected.',
               'dataset_id': DATASET, 'usage_id': LEDGER.name, 'usage_check_allowed': usage.get('allowed'),
               'ledger_groups_sha256': sha256_file(LEDGER / 'groups.json'),
               'ledger_identities': len(known), 'files': input_records,
               'unknown_accepted_union': len(candidates),
               'unknown_accepted_union_by_source': dict(sorted(Counter(k[0] for k in candidates).items())),
               'limitations': ['Ledger only captures recorded artifacts and cannot establish unseen activity outside the repo.',
                               'Different IDs, cross-site reposts, or ambiguous URLs may refer to the same vehicle.',
                               'Unknown identity is only a candidate; data quality and exposure history need verification.',
                               'Files and source snapshots can change after this audit.']}
    OUT.mkdir(parents=True)
    write_json(OUT / 'summary.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
