"""Derive a dataset with carefully scoped, source-traceable engine capacities.

Only development rows are read. Reference capacities are inferences from a
matching year/trim/market specification, not a verification of an individual car.
"""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile

from car_crawler.pipelines.csv_writer import atomic_csv
from car_crawler.utils.text import fold
from car_price_ml.data import fingerprint, git_commit, sha256_file, verify_dataset, write_json
from car_price_ml.quality import read_rows, write_quality


DATA = Path('data')
PARENT = DATA / 'ml' / 'used-cars-v1-e2136ec181400003'
REFERENCES = DATA / 'references' / 'vehicle_specs_20261211'
RULES = Path('examples/engine_reference_rules_20261211.json')
MATCH_FIELDS = ('brand', 'model', 'year', 'trim', 'fuel', 'transmission', 'origin')
UNSAFE_FLAGS = {'description_conflict_year', 'description_conflict_engine_capacity_l',
                'description_conflict_fuel', 'description_conflict_transmission',
                'description_ambiguous_year', 'description_ambiguous_engine_capacity_l',
                'description_ambiguous_fuel', 'description_ambiguous_transmission',
                'description_suspicious_engine_capacity_l'}
LOG_FIELDS = ('partition', 'source', 'listing_id', 'observation_id', 'snapshot_id', 'title',
              'brand', 'model', 'year', 'trim', 'fuel', 'transmission', 'origin',
              'field', 'before', 'after', 'engine_cc_in_reference', 'rule_id',
              'reference_url', 'reference_sha256', 'reference_note', 'retrieved_on', 'listing_url')


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parent = verify_dataset(PARENT)
    spec = json.loads(RULES.read_text(encoding='utf-8'))
    if spec['schema_version'] != 1 or parent['policy']['held_out_test_included']:
        raise ValueError('Unsupported reference schema or parent scope')
    for name in ('train.csv', 'validation.csv', 'excluded.csv', 'quarantine.csv'):
        if sha256_file(PARENT / name) != parent['artifacts'][name]:
            raise ValueError('Parent partition changed: ' + name)
    for reference in spec['references'].values():
        if sha256_file(REFERENCES / reference['snapshot']) != reference['sha256']:
            raise ValueError('Reference snapshot hash mismatch')
    keys = [tuple(str(rule[field]) for field in MATCH_FIELDS) for rule in spec['rules']]
    if len(set(keys)) != len(keys):
        raise ValueError('Reference rules contain ambiguous duplicate matching keys')
    index = dict(zip(keys, spec['rules']))
    accepted, changes, by_reason, by_rule = [], [], Counter(), Counter()
    sizes = {}
    for partition in ('train', 'validation'):
        rows = read_rows(PARENT / (partition + '.csv'))
        sizes[partition] = len(rows)
        for row in rows:
            if row['partition'] != partition:
                raise ValueError('Parent partition assignment changed')
            row['engine_capacity_origin'] = ('listing_or_prior_source' if row['engine_capacity_status'] == 'known'
                                             else row['engine_capacity_status'])
            row['engine_reference_id'] = ''
            key = tuple(row[field] for field in MATCH_FIELDS)
            rule = index.get(key)
            if rule is None or row['engine_capacity_l'] or row['engine_capacity_status'] != 'missing':
                accepted.append(row)
                continue
            flags = json.loads(row.get('quality_flags') or '[]')
            blocked = UNSAFE_FLAGS.intersection(flags)
            if blocked:
                by_reason['conflict_or_ambiguous_identity_flags'] += 1
                accepted.append(row)
                continue
            # Require year, model and trim stated in the listing title in addition
            # to structured fields; separators may differ, but tokens must match.
            compact = lambda text: re.sub(r'[^a-z0-9]', '', str(text).casefold())
            title = compact(row['title'])
            if not (compact(row['model']) in title and compact(row['year']) in title
                    and compact(row['trim']) in title):
                by_reason['title_does_not_confirm_year_model_trim'] += 1
                accepted.append(row)
                continue
            folded_title = fold(row['title'])
            if ('hybrid' in title or
                    (rule['origin'] == 'trong nước' and re.search(r'\b(?:nhap khau|import)\b', folded_title))):
                by_reason['title_may_conflict_with_rule'] += 1
                accepted.append(row)
                continue
            reference = spec['references'][rule['reference']]
            capacity = str(rule['engine_cc'] / 1000)
            row['engine_capacity_l'] = capacity
            row['engine_capacity_status'] = 'known'
            row['engine_capacity_origin'] = 'reference_inference'
            row['engine_reference_id'] = rule['id']
            row['quality_flags'] = json.dumps(sorted(set(flags + ['engine_capacity_inferred_reference'])), ensure_ascii=False)
            changes.append({**row, 'field': 'engine_capacity_l', 'before': '', 'after': capacity,
                            'engine_cc_in_reference': rule['engine_cc'], 'rule_id': rule['id'],
                            'reference_url': reference['url'], 'reference_sha256': reference['sha256'],
                            'reference_note': reference['note'], 'retrieved_on': spec['retrieved_on'],
                            'listing_url': row['url']})
            by_rule[rule['id']] += 1
            accepted.append(row)
    if not changes:
        raise ValueError('No verified matching rows; refusing to create an empty enrichment')
    if len({r['observation_id'] for r in accepted}) != len(accepted) or len(accepted) != parent['accepted']:
        raise ValueError('Parent observations do not match frozen partitions')
    original_ids = {r['observation_id'] for r in read_rows(PARENT / 'observations.csv')}
    if original_ids != {r['observation_id'] for r in accepted}:
        raise ValueError('Parent observation coverage mismatch')

    input_paths = [('parent/manifest.json', PARENT / 'manifest.json'),
                   ('parent/train.csv', PARENT / 'train.csv'),
                   ('parent/validation.csv', PARENT / 'validation.csv'),
                   ('parent/excluded.csv', PARENT / 'excluded.csv'),
                   ('parent/quarantine.csv', PARENT / 'quarantine.csv'),
                   ('rules/engine_reference_rules.json', RULES),
                   ('implementation/enrich_engine_references.py', Path(__file__))]
    input_paths += [('references/' + r['snapshot'], REFERENCES / r['snapshot'])
                    for _, r in sorted(spec['references'].items())]
    inputs = [{'path': name, 'archived_path': 'inputs/' + name, 'sha256': sha256_file(path),
               'bytes': path.stat().st_size} for name, path in input_paths]
    policy = {**parent['policy'], 'reference_enrichment': {
        'parent_dataset_id': parent['dataset_id'], 'parent_fingerprint': parent['fingerprint'],
        'field': 'engine_capacity_l', 'observed_year_assumed_as_model_year': True,
        'exact_match_fields': list(MATCH_FIELDS), 'title_confirms': ['model', 'year', 'trim'],
        'missing_only': True, 'conflicting_flags_skipped': sorted(UNSAFE_FLAGS),
        'units': 'cc / 1000 = litres', 'retrieved_on': spec['retrieved_on'],
        'evidence': 'external_model_reference_inference_not_vin_verified',
        'quality_flag': 'engine_capacity_inferred_reference', 'does_not_use_prices': True}}
    recipe = {'ml_schema_version': parent['ml_schema_version'],
              'crawler_schema_version': parent['crawler_schema_version'],
              'pipeline_version': parent['pipeline_version'],
              'implementation_sha256': fingerprint({'enrichment': sha256_file(__file__),
                                                     'parent': parent['implementation_sha256']}),
              'policy': policy, 'inputs': inputs}
    digest = fingerprint(recipe)
    dataset_id = 'used-cars-v1-' + digest[:16]
    destination = DATA / 'ml' / dataset_id
    fields = tuple(accepted[0].keys())
    if not destination.exists():
        with tempfile.TemporaryDirectory(prefix='.building-', dir=DATA / 'ml') as tmp:
            staging = Path(tmp)
            for (_, source), item in zip(input_paths, inputs):
                target = staging / item['archived_path']
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                if sha256_file(target) != item['sha256']:
                    raise ValueError('Input changed while copying')
            atomic_csv(staging / 'observations.csv', fields, accepted)
            for name in ('train', 'validation'):
                atomic_csv(staging / (name + '.csv'), fields,
                           [r for r in accepted if r['partition'] == name])
            for name in ('excluded.csv', 'quarantine.csv'):
                shutil.copyfile(PARENT / name, staging / name)
            atomic_csv(staging / 'engine_enrichments.csv', LOG_FIELDS, changes)
            names = ('observations.csv', 'train.csv', 'validation.csv', 'excluded.csv',
                     'quarantine.csv', 'engine_enrichments.csv')
            manifest = {**recipe, 'dataset_id': dataset_id, 'fingerprint': digest, 'git_commit': git_commit(),
                        'input_observations': parent['input_observations'], 'accepted': len(accepted),
                        'excluded': parent['excluded'], 'snapshot_ids': parent['snapshot_ids'],
                        'artifacts': {name: sha256_file(staging / name) for name in names}}
            write_json(staging / 'manifest.json', manifest)
            summary = {'dataset_id': dataset_id, 'parent_dataset_id': parent['dataset_id'],
                       'partition_sizes': sizes, 'enriched': len(changes), 'by_rule': dict(sorted(by_rule.items())),
                       'enriched_by_partition': dict(Counter(r['partition'] for r in changes)),
                       'unresolved_engine_missing': sum(r['engine_capacity_status'] == 'missing' for r in accepted),
                       'blocked_by_checks': dict(by_reason), 'quarantined_unchanged': parent['excluded'],
                       'references': spec['references'], 'artifact_sha256': manifest['artifacts'],
                       'test_included': False, 'inference_not_individual_vehicle_verification': True}
            write_json(staging / 'enrichment_summary.json', summary)
            write_quality(staging)
            (staging / 'README.md').write_text(
                '# Dữ liệu development bổ sung dung tích\n\n'
                f'Dataset `{dataset_id}`; dẫn xuất `{parent["dataset_id"]}`.\n\n'
                '`train.csv`, `validation.csv` giữ phân vai; `quarantine.csv` không thay đổi. '
                '`engine_enrichments.csv` ghi từng tin, dung tích, URL và hash nguồn; '
                '`inputs/` lưu quy tắc và bản chụp nguồn. `engine_capacity_origin=reference_inference` '
                'cho biết dung tích suy luận theo catalogue, chưa xác minh giấy đăng kiểm/VIN. '
                'Giả định năm sản xuất khớp đời mẫu, phiên bản và thị trường đã công bố; '
                'các xe không rõ cấu hình giữ thiếu. Không suy ra giá, kilomet hoặc người bán.\n\n'
                'Đây chỉ là tập development đã xem; chưa huấn luyện model cho bản này, '
                'chưa có Test độc lập. Cần ledger mới để bảo vệ các Test lịch sử trước fit.\n',
                encoding='utf-8')
            staging.rename(destination)
    manifest = verify_dataset(destination)
    for name, expected in manifest['artifacts'].items():
        if sha256_file(destination / name) != expected:
            raise ValueError('Enriched artifact hash mismatch: ' + name)
    print(json.dumps({'path': str(destination.resolve()), **json.loads(
        (destination / 'enrichment_summary.json').read_text(encoding='utf-8'))}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
