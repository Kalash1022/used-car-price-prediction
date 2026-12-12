"""Freeze a conservatively cleaned development-only dataset from audited CSVs.

Preserves the original Train/Validation assignment, quarantines uncertain
records, and never reads the held-out Test CSV. The output is not a new Test.
"""
from collections import Counter
import csv
import json
from pathlib import Path
import shutil
import sys
import tempfile

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.cleaning_rules_20261211 import normalize_fields
from car_price_ml.data import (EXCLUDED_FIELDS, ML_FIELDS, fingerprint, git_commit,
                               sha256_file, verify_dataset, write_json)
from car_price_ml.quality import read_rows, write_quality


DATA = Path('data')
SPLIT = DATA / 'partitions' / 'group-a8b86ddc17b8a764'
AUDIT = Path('reports/data_audit_20261211')
PARENT = DATA / 'ml' / 'used-cars-v1-dec485021d010071'
PARTITIONS = ('train', 'validation')
CONFLICT_FLAGS = {
    'price_conflict_description', 'price_ambiguous_description', 'price_damaged_vehicle',
    'price_out_of_range_low', 'description_conflict_seats', 'description_conflict_year',
}
EXTRA_FIELDS = ('mileage_original', 'mileage_status', 'partition')
CHANGE_FIELDS = ('partition', 'source', 'listing_id', 'observation_id', 'field', 'before', 'after', 'rule')


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parent = verify_dataset(PARENT)
    export = json.loads((SPLIT / 'export_manifest.json').read_text(encoding='utf-8'))
    audit = json.loads((AUDIT / 'summary.json').read_text(encoding='utf-8'))
    if export['dataset_id'] != parent['dataset_id'] or audit['source_split'] != export['split_id']:
        raise ValueError('Parent, split and audit do not match')
    pairs_path = AUDIT / 'cross_split_duplicate_candidates.csv'
    if sha256_file(pairs_path) != audit['artifacts'][pairs_path.name]['sha256']:
        raise ValueError('Duplicate candidates changed after audit')
    _, pairs = read_csv(pairs_path)
    if len(pairs) != audit['cross_partition_duplicate_candidates']:
        raise ValueError('Duplicate candidate count mismatch')
    candidate_ids = {p[side + '_observation_id'] for p in pairs for side in ('a', 'b')}
    parts, columns = {}, None
    for name in PARTITIONS:
        path = SPLIT / (name + '.csv')
        if sha256_file(path) != export['artifacts'][name + '.csv']['sha256']:
            raise ValueError('Input split changed: ' + name)
        header, rows = read_csv(path)
        if columns is not None and header != columns:
            raise ValueError('Split CSV headers differ')
        columns = header
        if len(rows) != export['artifacts'][name + '.csv']['rows']:
            raise ValueError('Input split row count changed')
        parts[name] = rows
    inputs = [row for name in PARTITIONS for row in parts[name]]
    ids = {row['observation_id'] for row in inputs}
    if len(ids) != len(inputs) or not candidate_ids <= ids:
        raise ValueError('Input IDs are duplicated or candidates are missing')
    if {r['group_id'] for r in parts['train']} & {r['group_id'] for r in parts['validation']}:
        raise ValueError('Input listing groups overlap')

    accepted, quarantined, changes = [], [], []
    counts = Counter()
    for name in PARTITIONS:
        for original in parts[name]:
            flags = set(json.loads(original.get('quality_flags') or '[]'))
            reasons = sorted(flags & CONFLICT_FLAGS)
            if original['observation_id'] in candidate_ids:
                reasons.append('cross_split_duplicate_candidate_unverified')
            if reasons:
                quarantined.append({**original, 'partition': name,
                                    'reasons': sorted(set(reasons)), 'validation_errors': []})
                counts.update(set(reasons))
                continue
            row, record_changes = normalize_fields(original)
            accepted.append({**row, 'partition': name})
            for field, old, new, rule in record_changes:
                counts['changed:' + field] += 1
                changes.append({'partition': name, 'source': row['source'], 'listing_id': row['listing_id'],
                                'observation_id': row['observation_id'], 'field': field,
                                'before': old, 'after': new, 'rule': rule})
    if len(accepted) + len(quarantined) != len(inputs) or not accepted:
        raise ValueError('Development coverage mismatch')
    if {r['group_id'] for r in accepted if r['partition'] == 'train'} & {
            r['group_id'] for r in accepted if r['partition'] == 'validation'}:
        raise ValueError('Derived partitions overlap')
    if candidate_ids & {r['observation_id'] for r in accepted}:
        raise ValueError('A cross-split candidate was not quarantined')

    rules_path = Path('car_price_ml/cleaning_rules_20261211.py')
    input_paths = [('parent/manifest.json', PARENT / 'manifest.json'),
                   ('split/export_manifest.json', SPLIT / 'export_manifest.json'),
                   ('split/train.csv', SPLIT / 'train.csv'),
                   ('split/validation.csv', SPLIT / 'validation.csv'),
                   ('audit/summary.json', AUDIT / 'summary.json'),
                   ('audit/cross_split_duplicate_candidates.csv', pairs_path),
                   ('implementation/cleaning_rules.py', rules_path),
                   ('implementation/clean_development.py', Path(__file__))]
    sources = [{'path': name, 'archived_path': 'inputs/' + name,
                'sha256': sha256_file(path), 'bytes': path.stat().st_size} for name, path in input_paths]
    policy = {'condition': 'used', 'min_seats': 4, 'max_seats': 9, 'timezone': 'UTC+07:00',
              'parent_dataset_id': parent['dataset_id'], 'parent_fingerprint': parent['fingerprint'],
              'parent_split_id': export['split_id'], 'scope': 'historical_train_and_validation_only',
              'held_out_test_included': False, 'existing_assignments_preserved': True,
              'cross_split_candidate_action': 'quarantine_both_without_claiming_identity',
              'quality_flags_quarantined': sorted(CONFLICT_FLAGS),
              'unverified_mileage': 'retain_parent_missing', 'imputation': 'not_performed',
              'category_rules': 'inputs/implementation/cleaning_rules.py',
              'category_rule_scope': 'explicit_exact_aliases_and_unicode_NFC',
              'limitations': ['No record or price evidence manually verified',
                              'Train and validation have prior model exposure',
                              'New independent time-based Test and current usage ledger required']}
    recipe = {'ml_schema_version': 1, 'crawler_schema_version': parent['crawler_schema_version'],
              'pipeline_version': 2,
              'implementation_sha256': fingerprint({'cleaner': sha256_file(__file__), 'rules': sha256_file(rules_path)}),
              'policy': policy, 'inputs': sources}
    digest = fingerprint(recipe)
    dataset_id = 'used-cars-v1-' + digest[:16]
    destination = DATA / 'ml' / dataset_id
    out_fields = (*ML_FIELDS, *EXTRA_FIELDS)
    if not destination.exists():
        with tempfile.TemporaryDirectory(prefix='.building-', dir=DATA / 'ml') as tmp:
            staging = Path(tmp)
            for (_, path), item in zip(input_paths, sources):
                target = staging / item['archived_path']
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
                if sha256_file(target) != item['sha256']:
                    raise ValueError('Input changed while copying')
            atomic_csv(staging / 'observations.csv', out_fields, accepted)
            atomic_csv(staging / 'excluded.csv', (*EXCLUDED_FIELDS, *EXTRA_FIELDS), quarantined)
            for name in PARTITIONS:
                atomic_csv(staging / (name + '.csv'), out_fields,
                           [row for row in accepted if row['partition'] == name])
            atomic_csv(staging / 'quarantine.csv', (*out_fields, 'reasons'), quarantined)
            atomic_csv(staging / 'changes.csv', CHANGE_FIELDS, changes)
            artifact_names = ('observations.csv', 'excluded.csv', 'train.csv', 'validation.csv',
                              'quarantine.csv', 'changes.csv')
            manifest = {**recipe, 'dataset_id': dataset_id, 'fingerprint': digest, 'git_commit': git_commit(),
                        'input_observations': len(inputs), 'accepted': len(accepted), 'excluded': len(quarantined),
                        'snapshot_ids': parent['snapshot_ids'],
                        'artifacts': {name: sha256_file(staging / name) for name in artifact_names}}
            write_json(staging / 'manifest.json', manifest)
            report = {'dataset_id': dataset_id, 'parent_dataset_id': parent['dataset_id'],
                      'parent_split_id': export['split_id'], 'input': {name: len(parts[name]) for name in PARTITIONS},
                      'accepted': {name: sum(row['partition'] == name for row in accepted) for name in PARTITIONS},
                      'quarantine': {name: sum(row['partition'] == name for row in quarantined) for name in PARTITIONS},
                      'quarantine_reasons': {k: v for k, v in sorted(counts.items()) if not k.startswith('changed:')},
                      'field_change_events': {k.removeprefix('changed:'): v for k, v in sorted(counts.items())
                                              if k.startswith('changed:')},
                      'changed_observations': len({r['observation_id'] for r in changes}),
                      'duplicate_candidate_pairs': len(pairs), 'duplicate_candidate_observations': len(candidate_ids),
                      'artifact_sha256': manifest['artifacts'], 'test_included': False}
            write_json(staging / 'cleaning_summary.json', report)
            write_quality(staging)
            (staging / 'README.md').write_text(
                '# Dữ liệu development đã xử lý\n\n'
                f'Dataset: `{dataset_id}`; nguồn `{parent["dataset_id"]}`.\n\n'
                '- `train.csv` và `validation.csv`: giữ nguyên phân vai cũ, đã chuẩn hóa theo quy tắc có lưu.\n'
                '- `quarantine.csv`: tin có cờ mâu thuẫn hoặc thuộc cặp nghi trùng; chưa khẳng định là sai.\n'
                '- `changes.csv`: từng giá trị đã chuẩn hóa và lý do; `inputs/` lưu bản nguồn/quy tắc.\n'
                '- `observations.csv` và `excluded.csv`: bản dataset tương thích schema lưu trữ của dự án.\n'
                '- `cleaning_summary.json`, `quality.md`, `manifest.json`: thống kê, hash và provenance.\n\n'
                'Dữ liệu chỉ gồm Train/Validation lịch sử, đã dùng cho phát triển. Tập Test cũ không nằm trong '
                'dataset này và đã được xem. Cần hoàn thành usage ledger, bảo vệ các nhóm Test và tạo Test '
                'mới trước khi đánh giá khách quan. Không gọi train mặc định với dataset này rồi gọi split ngẫu '
                'nhiên là Test độc lập. Chưa điền số thiếu từ dữ liệu toàn tập. Khi huấn luyện/dự đoán về sau '
                'phải dùng cùng `cleaning_rules_20261211.normalize_fields`.\n', encoding='utf-8')
            staging.rename(destination)
    manifest = verify_dataset(destination)
    if manifest['dataset_id'] != dataset_id:
        raise ValueError('Existing dataset does not match recipe')
    for name, expected in manifest['artifacts'].items():
        if sha256_file(destination / name) != expected:
            raise ValueError('Derived artifact hash mismatch: ' + name)
    for name in PARTITIONS:
        output_rows = read_rows(destination / (name + '.csv'))
        if any(row['partition'] != name for row in output_rows):
            raise ValueError('Partition assignment changed')
    print(json.dumps({'path': str(destination.resolve()), **json.loads(
        (destination / 'cleaning_summary.json').read_text(encoding='utf-8'))}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
