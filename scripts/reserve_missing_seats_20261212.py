"""Reserve the complete missing-seat pool and stage a provisional, unscored Test."""
import csv
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from car_price_ml.cleaning_rules_20261211 import normalize_fields
from car_price_ml.data import ML_FIELDS, fingerprint, observed_time, sha256_file, write_json
from scripts.audit_missing_seats_20261212 import SEAT_RE, attribute_key, identity, image_key, normalized

SOURCE = Path('D:/DATA/data/datasets/used-cars-v1-cefc90b244c173b6')
AUDIT = Path('reports/missing_seats_audit_20261212')
LEDGER = Path('data/reviews/usage-2c892337d07702bd')
ROOT = Path('data/reserved_tests')
IDENTIFIER = 'reserved-seats-20261212-v1'
CONFLICT_FLAGS = {'price_conflict_description', 'price_ambiguous_description', 'price_damaged_vehicle',
                  'price_out_of_range_low', 'description_conflict_seats', 'description_conflict_year',
                  'description_ambiguous_seats', 'description_ambiguous_year'}
YEAR_RE = re.compile(r'(?<!\d)(?:19|20)\d{2}(?!\d)')
OUTPUT_FIELDS = (*ML_FIELDS, 'mileage_original', 'mileage_status', 'seat_evidence_type', 'seat_evidence_title')


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def csv_write(path, fields, records):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(records)


def main():
    csv.field_size_limit(min(sys.maxsize, 2**31-1))
    destination = ROOT / IDENTIFIER
    if destination.exists():
        raise FileExistsError(destination)
    source_manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    if sha256_file(SOURCE / 'excluded.csv') != source_manifest['artifacts']['excluded.csv']:
        raise ValueError('Source excluded.csv hash mismatch')
    audit = json.loads((AUDIT / 'summary.json').read_text(encoding='utf-8'))
    if audit['source_excluded_sha256'] != source_manifest['artifacts']['excluded.csv']:
        raise ValueError('Audit/source mismatch')
    review_summary = json.loads((AUDIT / 'review_summary.json').read_text(encoding='utf-8'))
    desc_summary = json.loads((AUDIT / 'description_summary.json').read_text(encoding='utf-8'))
    if sha256_file(AUDIT / 'review_queue.csv') != review_summary['source_review_queue_sha256']:
        raise ValueError('Review queue hash mismatch')
    if sha256_file(AUDIT / 'description_hints.csv') != desc_summary['output_sha256']:
        raise ValueError('Description hints hash mismatch')
    queue = read_csv(AUDIT / 'review_queue.csv')
    if len(queue) != 6194 or len({identity(row) for row in queue}) != 6194:
        raise ValueError('Unexpected audit queue')
    queue_index = {identity(row): row for row in queue}
    hints = {identity(row): row for row in read_csv(AUDIT / 'description_hints.csv')}
    ledger_manifest = json.loads((LEDGER / 'manifest.json').read_text(encoding='utf-8'))
    if sha256_file(LEDGER / 'groups.json') != ledger_manifest['artifacts']['groups.json']:
        raise ValueError('Ledger groups hash mismatch')
    known = {identity(row) for row in json.loads((LEDGER / 'groups.json').read_text(encoding='utf-8'))}
    candidates = [row for row in read_csv(SOURCE / 'excluded.csv') if identity(row) in queue_index]
    if len(candidates) != 6194 or {identity(r) for r in candidates} != set(queue_index):
        raise ValueError('Candidate set differs from source')
    by_image, by_attributes = defaultdict(set), defaultdict(set)
    for row in candidates:
        key = identity(row)
        if json.loads(row.get('reasons') or '[]') != ['seats_unknown'] or key in known:
            raise ValueError('Candidate does not meet original pool conditions')
        if row.get('group_id') != fingerprint(list(key)):
            raise ValueError('Candidate group identity mismatch')
        if image_key(row):
            by_image[image_key(row)].add(key)
        if attribute_key(row):
            by_attributes[attribute_key(row)].add(key)
    selected, deferred, changes, groups, reason_counts = [], [], [], [], Counter()
    for original in candidates:
        key = identity(original)
        summary = queue_index[key]
        title = original.get('title') or ''
        title_values = sorted(set(int(v) for v in SEAT_RE.findall(title)))
        desc_values = {int(v) for v in hints.get(key, {}).get('description_seat_numbers_unverified', '').split('|') if v}
        flags = set(json.loads(original.get('quality_flags') or '[]'))
        reasons = []
        if not title_values:
            reasons.append('seat_evidence_missing')
        elif len(title_values) != 1:
            reasons.append('ambiguous_title_seat_claim')
        elif not 4 <= title_values[0] <= 9:
            reasons.append('title_seat_claim_outside_4_to_9')
        if title_values and desc_values and set(title_values) != desc_values:
            reasons.append('title_description_seat_claims_differ')
        compact_title = normalized(title)
        if not all(normalized(original.get(f)) and normalized(original.get(f)) in compact_title
                   for f in ('brand', 'model')):
            reasons.append('title_does_not_confirm_brand_model')
        title_years = set(YEAR_RE.findall(title))
        if title_years and title_years != {original.get('year')}:
            reasons.append('title_year_disagrees_or_is_ambiguous')
        if not original.get('year'):
            reasons.append('missing_year')
        if original.get('condition') != 'used':
            reasons.append('condition_not_used')
        if int(summary['shared_image_known_count']) or int(summary['matching_attributes_known_count']):
            reasons.append('possible_duplicate_with_seen_listing')
        image, attrs = image_key(original), attribute_key(original)
        if ((image and len(by_image[image]) > 1) or (attrs and len(by_attributes[attrs]) > 1)):
            reasons.append('possible_duplicate_within_candidate_pool')
        reasons.extend(sorted(flags & CONFLICT_FLAGS))
        groups.append({'source': key[0], 'listing_id': key[1], 'group_id': original['group_id']})
        if reasons:
            reasons = sorted(set(reasons))
            reason_counts.update(reasons)
            deferred.append({'source': key[0], 'listing_id': key[1], 'group_id': original['group_id'],
                             'reasons': '|'.join(reasons)})
            continue
        row, edits = normalize_fields(original)
        observed_year = observed_time(row['crawl_time']).year
        if int(row['year']) > observed_year:
            raise ValueError('Future production year')
        if int(row['car_age']) != observed_year - int(row['year']):
            raise ValueError('Age differs from UTC+7 observation time')
        row['seats'] = str(title_values[0])
        row['seat_evidence_type'] = 'unverified_listing_title_claim'
        row['seat_evidence_title'] = title
        for field, before, after, rule in edits:
            changes.append({'source': key[0], 'listing_id': key[1], 'field': field,
                            'before': before, 'after': after, 'rule': rule})
        changes.append({'source': key[0], 'listing_id': key[1], 'field': 'seats',
                        'before': '', 'after': row['seats'], 'rule': 'listing_title_claim_unverified'})
        if row.get('mileage_status') in ('zero_unverified', 'conflict'):
            before = row.get('mileage', '')
            row.update({'mileage': '', 'mileage_per_year': '', 'mileage_missing': '1'})
            new_flags = set(json.loads(row.get('quality_flags') or '[]'))
            new_flags.add('mileage_not_used_unverified_or_conflicting')
            row['quality_flags'] = json.dumps(sorted(new_flags), ensure_ascii=False)
            changes.append({'source': key[0], 'listing_id': key[1], 'field': 'mileage',
                            'before': before, 'after': '', 'rule': 'unverified_or_conflicting'})
        selected.append(row)
    if len(selected) + len(deferred) != len(groups):
        raise ValueError('Candidate coverage mismatch')
    ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.building-reserved-', dir=ROOT) as tmp:
        folder = Path(tmp)
        write_json(folder / 'groups.json', sorted(groups, key=lambda row: row['group_id']))
        csv_write(folder / 'test_candidates.csv', OUTPUT_FIELDS, selected)
        csv_write(folder / 'deferred.csv', ('source', 'listing_id', 'group_id', 'reasons'), deferred)
        csv_write(folder / 'changes.csv', ('source', 'listing_id', 'field', 'before', 'after', 'rule'), changes)
        policy = {'scope': 'historical_used_car_listings_with_missing_seats',
                  'status': 'provisional_unscored_test_candidates', 'source_dataset': SOURCE.name,
                  'source_excluded_sha256': source_manifest['artifacts']['excluded.csv'],
                  'ledger_at_selection': LEDGER.name, 'seat_evidence': 'single explicit 4-9 seat claim in listing title; not independently verified',
                  'conflicting_description_seat_numbers': 'defer', 'duplicate_candidates': 'defer on exact primary image or matching attributes against known/pool',
                  'known_duplicate_key': ['brand', 'model', 'year', 'mileage', 'fuel', 'transmission'],
                  'quality_flags_deferred': sorted(CONFLICT_FLAGS), 'model_predictions_or_metrics_used': False,
                  'price_values_used_for_selection': False, 'price_quality_flags_used_for_exclusion': True,
                  'observation_timezone': 'UTC+07:00',
                  'limitations': ['Retrospective data and aggregate reviews predate selection.',
                                  'Listing title seat claim is not manufacturer verification.',
                                  'Candidate matching can yield false positives and miss reposts.',
                                  'Pool of 6194 is reserved, but unverified seats and identity require manual review.',
                                  'This is not an independent prospective holdout and is not scored.']}
        write_json(folder / 'policy.json', policy)
        artifact_names = ('groups.json', 'test_candidates.csv', 'deferred.csv', 'changes.csv', 'policy.json')
        hashes = {name: sha256_file(folder / name) for name in artifact_names}
        manifest = {'schema_version': 1, 'kind': 'reserved_test_candidates', 'id': IDENTIFIER,
                    'group_count': len(groups), 'groups_sha256': hashes['groups.json'],
                    'provisional_test_rows': len(selected), 'deferred_rows': len(deferred),
                    'source_dataset': SOURCE.name, 'source_excluded_sha256': source_manifest['artifacts']['excluded.csv'],
                    'audit_queue_sha256': sha256_file(AUDIT / 'review_queue.csv'),
                    'description_hints_sha256': sha256_file(AUDIT / 'description_hints.csv'),
                    'script_sha256': sha256_file(Path(__file__)), 'artifacts': hashes,
                    'deferred_reason_counts': dict(sorted(reason_counts.items())), 'evaluated': False}
        write_json(folder / 'manifest.json', manifest)
        folder.rename(destination)
    print(json.dumps({'directory': str(destination), 'reserved': len(groups), 'provisional_test': len(selected),
                      'deferred': len(deferred), 'reason_counts': dict(reason_counts), 'evaluated': False},
                     ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
