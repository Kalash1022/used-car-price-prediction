"""Import the supplied DATA snapshot and freeze grouped ML partitions.

Run from the repository root. Source files remain untouched. Candidate links are
conservative indications, not assertions that two listings are the same car.
"""
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import shutil
import tempfile
import unicodedata

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.data import (EXCLUDED_FIELDS, ML_FIELDS, fingerprint, git_commit,
                               observed_time, sha256_file, verify_dataset, write_json)
from car_price_ml.quality import read_rows, write_quality
from car_price_ml.splitting import group_split, partition_rows, validate_split
from car_price_ml.usage import TEST_ROLES, load_usage
from scripts.export_split_csv import export_split_csv

SOURCE = Path('D:/DATA/data/datasets/used-cars-v1-cefc90b244c173b6')
DATA = Path('data')
USAGE = 'usage-894f374f455145fc'
EXPECTED = '8485e7f57efce5b7163676631ad3347f2fc27cc8f69c1f578a38d1b170a65044'
FIELDS = (*ML_FIELDS, 'mileage_original', 'mileage_status')


def normalized(value):
    text = unicodedata.normalize('NFKD', str(value or '').casefold()).replace('đ', 'd')
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in text if not unicodedata.combining(c)))


def signature(row):
    fields = ('brand', 'model', 'year', 'mileage', 'fuel', 'transmission', 'seats')
    values = tuple(normalized(row.get(k)) for k in fields)
    try:
        valid_mileage = float(row.get('mileage') or 0) > 0
    except ValueError:
        valid_mileage = False
    if not all(values) or not valid_mileage or values[1] in ('other', 'unknown', 'dongkhac'):
        return None
    return values


def image_key(row):
    value = (row.get('image') or '').split('?')[0].strip().lower()
    if not value.startswith(('http://', 'https://')) or any(x in value for x in ('noimage', 'no-image', 'default', 'placeholder')):
        return None
    return value


def main():
    source_manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    if sha256_file(SOURCE / 'observations.csv') != EXPECTED or source_manifest['artifacts']['observations.csv'] != EXPECTED:
        raise ValueError('Source observations differ from expected frozen hash')
    usage, entries = load_usage(USAGE, DATA)
    protected = {e['group_id'] for e in entries if TEST_ROLES & {m['role'] for m in e['memberships']}}
    rows = read_rows(SOURCE / 'observations.csv')
    if len(rows) != source_manifest['accepted'] or len({r['group_id'] for r in rows}) != len(rows):
        raise ValueError('Source size or group uniqueness mismatch')
    known = {e['group_id'] for e in entries}
    history, history_seen = [], []
    for path in sorted((DATA / 'ml').glob('*/observations.csv')):
        for row in read_rows(path):
            if row['group_id'] in protected:
                history.append(row)
            if row['group_id'] in known:
                history_seen.append(row)
    history_signatures = {v for r in history if (v := signature(r))}
    history_images = {v for r in history if (v := image_key(r))}
    seen_signatures = {v for r in history_seen if (v := signature(r))}
    seen_images = {v for r in history_seen if (v := image_key(r))}
    accepted, excluded, previously_seen = [], [], set()
    counts = Counter()
    for row in rows:
        if row['group_id'] != fingerprint([row['source'], row['listing_id']]):
            raise ValueError('Unexpected group identifier')
        if row['condition'] != 'used' or not 4 <= float(row['seats']) <= 9 or float(row['price']) <= 0:
            raise ValueError('Source row outside modeling scope')
        if int(row['car_age']) != observed_time(row['crawl_time']).year - int(row['year']):
            raise ValueError('Source age does not match observation time')
        reasons = []
        if row['group_id'] in protected:
            reasons.append('historical_test_group')
        elif signature(row) in history_signatures or image_key(row) in history_images:
            reasons.append('possible_historical_test_duplicate')
        if reasons:
            excluded.append({**row, 'reasons': reasons, 'validation_errors': []})
            counts.update(reasons)
            continue
        if row['group_id'] in known or signature(row) in seen_signatures or image_key(row) in seen_images:
            previously_seen.add(row['observation_id'])
        row = {key: row.get(key, '') for key in FIELDS}
        if row['mileage_status'] in ('conflict', 'zero_unverified'):
            row['mileage'] = ''
            row['mileage_per_year'] = ''
            row['mileage_missing'] = '1'
            flags = json.loads(row['quality_flags'] or '[]')
            flags.append('mileage_not_used_unverified_or_conflicting')
            row['quality_flags'] = json.dumps(sorted(set(flags)), ensure_ascii=False)
            counts['mileage_marked_missing'] += 1
        accepted.append(row)
    # Union connected candidate listings so candidate matches cannot cross splits.
    parent = list(range(len(accepted)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def join(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[max(a, b)] = min(a, b)
    seen_sig, seen_img = {}, {}
    for i, row in enumerate(accepted):
        for key, seen in ((signature(row), seen_sig), (image_key(row), seen_img)):
            if key is not None:
                if key in seen:
                    join(i, seen[key])
                else:
                    seen[key] = i
    members = defaultdict(list)
    for i, row in enumerate(accepted):
        members[find(i)].append(row['group_id'])
    cluster_for_root = {k: fingerprint(sorted(v)) for k, v in members.items()}
    pseudo = [{**row, 'group_id': cluster_for_root[find(i)]} for i, row in enumerate(accepted)]
    input_paths = [('parent/observations.csv', SOURCE / 'observations.csv'),
                   ('parent/manifest.json', SOURCE / 'manifest.json'),
                   ('usage/manifest.json', DATA / 'reviews' / USAGE / 'manifest.json'),
                   ('usage/groups.json', DATA / 'reviews' / USAGE / 'groups.json')]
    inputs = [{'path': name, 'archived_path': 'inputs/' + name,
               'sha256': sha256_file(path), 'bytes': path.stat().st_size} for name, path in input_paths]
    policy = {'condition': 'used', 'min_seats': 4, 'max_seats': 9, 'timezone': 'UTC+07:00',
              'parent_dataset_id': source_manifest['dataset_id'], 'parent_fingerprint': source_manifest['fingerprint'],
              'historical_usage_id': USAGE, 'historical_test_removed': counts['historical_test_group'],
              'historical_candidate_removed': counts['possible_historical_test_duplicate'],
              'mileage_missing_statuses': ['conflict', 'zero_unverified'],
              'precomputed_mileage_estimates_used': False, 'automatic_vehicle_merges': False,
              'test_excludes_known_historical_groups_and_signature_or_image_candidates': True,
              'candidate_grouping': ['same_image_url_without_query_excluding_placeholders',
                                     'exact_normalized_brand_model_year_positive_mileage_fuel_transmission_seats']}
    recipe = {'ml_schema_version': 1, 'crawler_schema_version': source_manifest['crawler_schema_version'],
              'pipeline_version': 2, 'implementation_sha256': sha256_file(__file__), 'policy': policy, 'inputs': inputs}
    digest = fingerprint(recipe)
    dataset_id = 'used-cars-v1-' + digest[:16]
    destination = DATA / 'ml' / dataset_id
    if not destination.exists():
        with tempfile.TemporaryDirectory(prefix='.building-', dir=DATA / 'ml') as tmp:
            staging = Path(tmp)
            for (_, path), item in zip(input_paths, inputs):
                target = staging / item['archived_path']
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
                if sha256_file(target) != item['sha256']:
                    raise ValueError('Input changed during copy')
            atomic_csv(staging / 'observations.csv', FIELDS, accepted)
            atomic_csv(staging / 'excluded.csv', (*EXCLUDED_FIELDS, 'mileage_original', 'mileage_status'), excluded)
            manifest = {**recipe, 'dataset_id': dataset_id, 'fingerprint': digest, 'git_commit': git_commit(),
                        'input_observations': len(rows), 'accepted': len(accepted), 'excluded': len(excluded),
                        'snapshot_ids': source_manifest['snapshot_ids'],
                        'artifacts': {n: sha256_file(staging / n) for n in ('observations.csv', 'excluded.csv')}}
            write_json(staging / 'manifest.json', manifest)
            write_quality(staging)
            staging.rename(destination)
    verify_dataset(destination)
    saved_rows = read_rows(destination / 'observations.csv')
    if len(saved_rows) != len(accepted):
        raise ValueError('Unexpected existing derived dataset')
    raw_split = group_split(pseudo, seed=42)
    # Keep all known historical listings and their candidate neighbors in
    # development, swapping whole clusters with unseen Train clusters.
    cluster_rows = defaultdict(list)
    for row in pseudo:
        cluster_rows[row['group_id']].append(row['observation_id'])
    id_cluster = {obs: cluster for cluster, ids in cluster_rows.items() for obs in ids}
    seen_clusters = {id_cluster[obs] for obs in previously_seen}
    train_clusters = {id_cluster[obs] for obs in raw_split['partitions']['train']}
    test_clusters = {id_cluster[obs] for obs in raw_split['partitions']['test']}
    to_move = sorted(test_clusters & seen_clusters)
    substitutes = sorted(train_clusters - seen_clusters)
    if len(substitutes) < len(to_move):
        raise ValueError('Not enough unseen clusters for the Test holdout')
    for old, new in zip(to_move, substitutes):
        test_clusters.remove(old)
        train_clusters.add(old)
        train_clusters.remove(new)
        test_clusters.add(new)
    raw_split['partitions']['train'] = sorted(obs for cluster in train_clusters for obs in cluster_rows[cluster])
    raw_split['partitions']['test'] = sorted(obs for cluster in test_clusters for obs in cluster_rows[cluster])
    payload = {**raw_split, 'strategy': 'candidate_group', 'dataset_id': dataset_id, 'dataset_fingerprint': digest}
    split_id = 'group-' + fingerprint(payload)[:16]
    split = {'split_id': split_id, **payload}
    validate_split(saved_rows, split)
    path = DATA / 'splits' / (split_id + '.json')
    if path.exists() and json.loads(path.read_text(encoding='utf-8')) != split:
        raise ValueError('Existing split differs')
    if not path.exists():
        write_json(path, split)
    parts = partition_rows(saved_rows, split)
    partition_index = {r['observation_id']: name for name, values in parts.items() for r in values}
    by_cluster = defaultdict(set)
    for row in pseudo:
        by_cluster[row['group_id']].add(partition_index[row['observation_id']])
    if any(len(v) != 1 for v in by_cluster.values()):
        raise ValueError('Candidate cluster spans partitions')
    output, exported = export_split_csv(path, DATA, DATA / 'partitions' / split_id)
    summary = {'source': str(SOURCE / 'observations.csv'), 'source_sha256': EXPECTED,
               'dataset_id': dataset_id, 'split_id': split_id, 'seed': 42,
               'source_rows': len(rows), 'accepted': len(accepted), 'excluded': len(excluded),
               'counts': dict(counts), 'candidate_clusters': len(members),
               'candidate_multi_listing_clusters': sum(len(v) > 1 for v in members.values()),
               'largest_candidate_cluster': max(map(len, members.values())),
               'historical_or_candidate_development_rows': len(previously_seen),
               'test_clusters_swapped_to_development': len(to_move),
               'partitions': {name: {'rows': len(values), 'sources': dict(Counter(r['source'] for r in values))}
                              for name, values in parts.items()},
               'csv_output': str(output), 'exports': exported['artifacts']}
    write_json(output / 'preparation_summary.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
