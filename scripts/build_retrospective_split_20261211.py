"""Repartition existing development data for diagnostic use, never as a fresh Test."""
from collections import Counter
import csv
import json
from pathlib import Path
import random
import tempfile

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.data import fingerprint, sha256_file, verify_dataset, write_json
from car_price_ml.quality import read_rows
from car_price_ml.splitting import validate_split
from scripts.audit_development_data_20261211 import duplicate_candidates

DATA = Path('data')
DATASET = 'used-cars-v1-d35c47b5b4f3a7ac'
SEED = 42


def main():
    source = DATA / 'ml' / DATASET
    manifest = verify_dataset(source)
    for name in ('train.csv', 'validation.csv'):
        if sha256_file(source / name) != manifest['artifacts'][name]:
            raise ValueError('Partition hash mismatch: ' + name)
    train, validation = read_rows(source / 'train.csv'), read_rows(source / 'validation.csv')
    rows = train + validation
    if len(rows) != manifest['accepted'] or {r['observation_id'] for r in rows} != {
            r['observation_id'] for r in read_rows(source / 'observations.csv')}:
        raise ValueError('Partition coverage mismatch')
    groups = sorted({r['group_id'] for r in validation})
    random.Random(SEED).shuffle(groups)
    chosen = set(groups[:len(groups) // 2])
    labels = {r['group_id']: ('train' if r['partition'] == 'train' else
                              'validation' if r['group_id'] in chosen else 'test') for r in rows}
    if {r['group_id'] for r in train} & {r['group_id'] for r in validation}:
        raise ValueError('Old partitions share groups')
    # Candidate matches are not asserted to be the same vehicle. Put linked
    # candidates into one partition and retain all original observations.
    index = {r['observation_id']: r for r in rows}
    parent = {group: group for group in labels}
    def find(group):
        while parent[group] != group:
            parent[group] = parent[parent[group]]
            group = parent[group]
        return group
    priority = {'train': 0, 'validation': 1, 'test': 2}
    assignments = dict(labels)
    all_pairs, skipped_all = set(), Counter()
    while True:
        numbered = [{**r, 'partition': assignments[r['group_id']]} for r in rows]
        pairs, skipped = duplicate_candidates(numbered)
        skipped_all.update(skipped)
        if not pairs:
            break
        for pair in pairs:
            all_pairs.add((pair['a_observation_id'], pair['b_observation_id']))
            a, b = (find(index[pair[k + '_observation_id']]['group_id']) for k in ('a', 'b'))
            if a != b:
                parent[b] = a
        component_labels = {}
        for group, label in assignments.items():
            root = find(group)
            if root not in component_labels or priority[label] < priority[component_labels[root]]:
                component_labels[root] = label
        updated = {group: component_labels[find(group)] for group in assignments}
        if updated == assignments:
            raise ValueError('Cannot resolve candidate pairs across partitions')
        assignments = updated
    partitions = {name: sorted(r['observation_id'] for r in rows if assignments[r['group_id']] == name)
                  for name in ('train', 'validation', 'test')}
    payload = {'schema_version': 1, 'strategy': 'retrospective_group_candidates', 'seed': SEED,
               'ratios': [len(partitions[n]) / len(rows) for n in ('train', 'validation', 'test')],
               'partitions': partitions, 'dataset_id': DATASET, 'dataset_fingerprint': manifest['fingerprint']}
    split = {'split_id': 'group-' + fingerprint(payload)[:16], **payload}
    validate_split(rows, split)
    old = json.loads((DATA / 'splits' / 'group-a8b86ddc17b8a764.json').read_text(encoding='utf-8'))
    parent_rows = read_rows(DATA / 'ml' / old['dataset_id'] / 'observations.csv')
    old_index = {r['observation_id']: r for r in parent_rows}
    old_test_groups = {old_index[identifier]['group_id'] for identifier in old['partitions']['test']}
    if old_test_groups & set(labels):
        raise ValueError('Dataset contains old Test groups')
    split_path = DATA / 'splits' / (split['split_id'] + '.json')
    split_path.parent.mkdir(parents=True, exist_ok=True)
    if split_path.exists() and json.loads(split_path.read_text(encoding='utf-8')) != split:
        raise ValueError('Existing split differs')
    output = DATA / 'partitions' / (split['split_id'] + '-retrospective-v3')
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.retrospective-', dir=output.parent) as tmp:
        staging = Path(tmp)
        fields = [*rows[0], 'prior_partition']
        for name in partitions:
            selected = [{**r, 'prior_partition': r['partition'], 'partition': name}
                        for r in rows if assignments[r['group_id']] == name]
            atomic_csv(staging / (name + '.csv'), fields, selected)
        info = {'dataset_id': DATASET, 'dataset_fingerprint': manifest['fingerprint'],
                'split_id': split['split_id'], 'seed': SEED,
                'sizes': {n: len(ids) for n, ids in partitions.items()},
                'cross_partition_candidate_pairs_grouped': len(all_pairs), 'skipped_candidate_buckets': dict(skipped_all),
                'source_test_groups_excluded': len(old_test_groups),
                'limitation': 'Retrospective: all samples have prior development exposure. Not an independent or fresh Test.',
                'source_data_manifest_sha256': sha256_file(source / 'manifest.json'),
                'artifacts': {n + '.csv': sha256_file(staging / (n + '.csv')) for n in partitions}}
        write_json(staging / 'manifest.json', info)
        (staging / 'README.txt').write_text(info['limitation'] + '\n', encoding='utf-8')
        staging.rename(output)
    if not split_path.exists():
        write_json(split_path, split)
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
