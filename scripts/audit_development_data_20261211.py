"""Audit frozen Train and Validation CSVs without opening the Test CSV.

The result is a review queue, not an instruction to change or delete records.
The original source and all model artifacts are left untouched.
"""
from collections import Counter, defaultdict
import csv
from itertools import combinations
import json
from pathlib import Path
import sys

from car_price_ml.data import sha256_file
from scripts.prepare_data_20261211 import SOURCE, image_key, normalized, signature


SPLIT = Path('data/partitions/group-a8b86ddc17b8a764')
OUTPUT = Path('reports/data_audit_20261211')
PARTITIONS = ('train', 'validation')
RECORD_FIELDS = ('partition', 'source', 'listing_id', 'title', 'brand', 'model',
                 'trim', 'year', 'price', 'mileage', 'mileage_original',
                 'mileage_status', 'fuel', 'seats', 'engine_capacity_l',
                 'origin', 'location', 'seller_type', 'quality_flags',
                 'url', 'image', 'snapshot_id', 'observation_id', 'group_id',
                 'source_file', 'source_row', 'response_file')
PRIORITY_FIELDS = ('reasons', *RECORD_FIELDS)
MISSING_FIELDS = ('missing_fields', *RECORD_FIELDS)
PAIR_FIELDS = ('candidate_reasons', 'a_partition', 'a_source', 'a_listing_id', 'a_title',
               'a_url', 'a_observation_id', 'a_mileage_status', 'a_mileage_original',
               'b_partition', 'b_source', 'b_listing_id', 'b_title', 'b_url',
               'b_observation_id', 'b_mileage_status', 'b_mileage_original')
EVIDENCE_FIELDS = ('partition', 'source', 'listing_id', 'title', 'url', 'observation_id',
                   'audit_file', 'field', 'action', 'reported_value', 'evidence_value',
                   'result_value', 'reason', 'excerpt', 'source_file', 'response_file')


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def read_partition(name, export):
    path = SPLIT / (name + '.csv')
    actual = sha256_file(path)
    if actual != export['artifacts'][name + '.csv']['sha256']:
        raise ValueError(f'{name}: CSV hash differs from frozen export manifest')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = [{**row, 'partition': name} for row in csv.DictReader(stream)]
    if len(rows) != export['artifacts'][name + '.csv']['rows']:
        raise ValueError(f'{name}: row count differs from frozen export manifest')
    return rows


def alias_candidates(rows, field):
    buckets = defaultdict(Counter)
    for row in rows:
        value = row.get(field, '').strip()
        if value:
            buckets[normalized(value)][value] += 1
    output = []
    for key, values in buckets.items():
        if key and len(values) > 1:
            variants = sorted(values.items(), key=lambda item: (-item[1], item[0]))
            output.append({'field': field, 'normalized_key': key,
                           'suggested_label_for_review': variants[0][0],
                           'variants': json.dumps(dict(variants), ensure_ascii=False),
                           'total_rows': sum(values.values()),
                           'note': 'candidate only; inspect context before mapping'})
    return sorted(output, key=lambda row: (-row['total_rows'], row['field'], row['normalized_key']))


def duplicate_candidates(rows):
    by_signature, by_image = defaultdict(list), defaultdict(list)
    for row in rows:
        # The original mileage may be conflicting; using it here only proposes a
        # pair for manual inspection, never assigns an actual vehicle identity.
        key = signature({**row, 'mileage': row.get('mileage_original', '')})
        image = image_key(row)
        if key:
            by_signature[key].append(row)
        if image:
            by_image[image].append(row)
    pairs, skipped = {}, Counter()
    for buckets, reason in ((by_signature, 'same_vehicle_attributes_and_original_mileage'),
                            (by_image, 'same_image_url_without_query')):
        for group in buckets.values():
            if len({r['partition'] for r in group}) < 2:
                continue
            if len(group) > 60:
                skipped[reason] += 1
                continue
            for a, b in combinations(group, 2):
                if a['partition'] == b['partition']:
                    continue
                a, b = sorted((a, b), key=lambda r: (r['partition'], r['observation_id']))
                key = (a['observation_id'], b['observation_id'])
                if key not in pairs:
                    pairs[key] = {'candidate_reasons': set(), 'a': a, 'b': b}
                pairs[key]['candidate_reasons'].add(reason)
    result = []
    for key in sorted(pairs):
        item = pairs[key]
        row = {'candidate_reasons': '|'.join(sorted(item['candidate_reasons']))}
        for prefix in ('a', 'b'):
            for field in ('partition', 'source', 'listing_id', 'title', 'url', 'observation_id',
                          'mileage_status', 'mileage_original'):
                row[prefix + '_' + field] = item[prefix].get(field, '')
        result.append(row)
    return result, dict(skipped)


def source_evidence(rows):
    manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    index = {row['observation_id']: row for row in rows}
    result, inputs = [], {}
    for name in ('description_audit.csv', 'price_audit.csv'):
        path = SOURCE / name
        digest = sha256_file(path)
        if digest != manifest['artifacts'][name]:
            raise ValueError('Source audit changed since manifest: ' + name)
        inputs[name] = digest
        with path.open(encoding='utf-8-sig', newline='') as stream:
            for evidence in csv.DictReader(stream):
                row = index.get(evidence['observation_id'])
                if row is None:
                    continue
                if (row['source'], row['listing_id']) != (evidence['source'], evidence['listing_id']):
                    raise ValueError('Evidence identity differs from frozen observation')
                price = name == 'price_audit.csv'
                result.append({**row, 'audit_file': name, 'field': 'price' if price else evidence['field'],
                               'action': evidence['action'],
                               'reported_value': evidence.get('reported_price' if price else 'reported_value', ''),
                               'evidence_value': evidence.get('evidence_price' if price else 'description_value', ''),
                               'result_value': evidence.get('result_price' if price else 'result_value', ''),
                               'reason': evidence.get('reason', ''),
                               'excerpt': evidence.get('evidence' if price else 'excerpt', ''),
                               'response_file': evidence.get('response_file', '')})
    return result, inputs


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    export = json.loads((SPLIT / 'export_manifest.json').read_text(encoding='utf-8'))
    parts = {name: read_partition(name, export) for name in PARTITIONS}
    train_groups = {row['group_id'] for row in parts['train']}
    validation_groups = {row['group_id'] for row in parts['validation']}
    if train_groups & validation_groups:
        raise ValueError('Train and Validation have overlapping listing groups')
    rows = parts['train'] + parts['validation']
    priority, missing, flags = [], [], Counter()
    for row in rows:
        observed_flags = json.loads(row['quality_flags'] or '[]')
        flags.update(observed_flags)
        reasons = []
        for flag in observed_flags:
            if flag.startswith(('description_conflict_', 'price_conflict_', 'price_low_',
                                'price_out_of_range_', 'price_damaged_', 'price_ambiguous_',
                                'description_ambiguous_', 'description_suspicious_')):
                reasons.append(flag)
        if row['mileage_status'] in ('zero_unverified', 'conflict', 'low_review',
                                      'high_annual_review', 'high_young_review'):
            reasons.append('mileage_status:' + row['mileage_status'])
        if reasons:
            priority.append({**row, 'reasons': '|'.join(sorted(set(reasons)))})
        missing_values = [field for field in ('trim', 'seller_type', 'body_type') if not row.get(field)]
        if not row.get('engine_capacity_l') and row['engine_capacity_status'] != 'not_applicable':
            missing_values.append('engine_capacity_l')
        if not row.get('mileage'):
            missing_values.append('mileage')
        if normalized(row.get('origin')) in ('', 'dangcapnhat', 'unknown', 'khongro'):
            missing_values.append('origin_unknown')
        if missing_values:
            missing.append({**row, 'missing_fields': '|'.join(missing_values)})
    aliases = []
    for field in ('brand', 'model', 'trim', 'origin', 'location', 'body_type'):
        aliases.extend(alias_candidates(rows, field))
    aliases.sort(key=lambda row: (-row['total_rows'], row['field'], row['normalized_key']))
    candidates, skipped = duplicate_candidates(rows)
    evidence, evidence_hashes = source_evidence(rows)
    fields = ('brand', 'model', 'trim', 'mileage', 'engine_capacity_l', 'seller_type', 'origin', 'body_type')
    missing_summary = {field: sum(not r.get(field) for r in rows) for field in fields}
    missing_summary['engine_capacity_missing_applicable'] = sum(
        not r.get('engine_capacity_l') and r['engine_capacity_status'] != 'not_applicable' for r in rows)
    missing_summary['engine_capacity_not_applicable_electric'] = sum(
        r['engine_capacity_status'] == 'not_applicable' for r in rows)
    summary = {'source_split': export['split_id'], 'dataset_id': export['dataset_id'],
               'scope': 'Train + Validation only; no Test CSV opened',
               'input_sha256': {name: export['artifacts'][name + '.csv']['sha256'] for name in PARTITIONS},
               'source_audit_sha256': evidence_hashes,
               'rows': {name: len(part) for name, part in parts.items()}, 'total_rows': len(rows),
               'source_counts': dict(Counter(r['source'] for r in rows)),
               'missing_counts': missing_summary, 'quality_flags': dict(sorted(flags.items())),
               'mileage_status': dict(Counter(r['mileage_status'] for r in rows)),
               'origin_values': dict(Counter(r['origin'] or '(missing)' for r in rows)),
               'seller_type_by_source': {source: dict(Counter(r['seller_type'] or '(missing)' for r in rows
                                                              if r['source'] == source))
                                         for source in sorted({r['source'] for r in rows})},
               'priority_queue_rows': len(priority), 'missing_queue_rows': len(missing),
               'cross_partition_duplicate_candidates': len(candidates),
               'archived_evidence_rows': len(evidence),
               'candidate_buckets_skipped_larger_than_60': skipped,
               'alias_candidate_groups': len(aliases),
               'notes': ['Reasons and missing fields overlap; do not sum queue counts.',
                         'Duplicate and alias candidates require review; no automatic changes.',
                         'Descriptions and prices are from source audit extracts, not verified against full HTML.',
                         'No HTML response verification, training, prediction, or Test scoring performed.']}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / 'priority_review.csv', PRIORITY_FIELDS, priority)
    write_csv(OUTPUT / 'missing_fields_review.csv', MISSING_FIELDS, missing)
    write_csv(OUTPUT / 'cross_split_duplicate_candidates.csv', PAIR_FIELDS, candidates)
    write_csv(OUTPUT / 'source_evidence.csv', EVIDENCE_FIELDS, evidence)
    write_csv(OUTPUT / 'normalization_candidates.csv',
              ('field', 'normalized_key', 'suggested_label_for_review', 'variants', 'total_rows', 'note'), aliases)
    artifacts = {}
    for name, expected in (('priority_review.csv', len(priority)), ('missing_fields_review.csv', len(missing)),
                           ('cross_split_duplicate_candidates.csv', len(candidates)),
                           ('source_evidence.csv', len(evidence)),
                           ('normalization_candidates.csv', len(aliases))):
        path = OUTPUT / name
        with path.open(encoding='utf-8-sig', newline='') as stream:
            count = sum(1 for _ in csv.DictReader(stream))
        if count != expected:
            raise ValueError('Review CSV row count mismatch: ' + name)
        artifacts[name] = {'rows': count, 'sha256': sha256_file(path)}
    summary['artifacts'] = artifacts
    (OUTPUT / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
