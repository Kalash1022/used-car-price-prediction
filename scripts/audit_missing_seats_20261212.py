"""Inventory excluded unknown-seat listings and potential matches without price scoring."""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from scripts.prepare_data_20261211 import image_key, normalized

SOURCE = Path('D:/DATA/data/datasets/used-cars-v1-cefc90b244c173b6')
LEDGER = Path('data/reviews/usage-2c892337d07702bd')
OUT = Path('reports/missing_seats_audit_20261212')
FIELDS = ('source', 'listing_id', 'url', 'title', 'brand', 'model', 'year', 'trim',
          'fuel', 'transmission', 'body_type', 'origin', 'location', 'mileage',
          'mileage_status', 'image', 'crawl_time', 'quality_flags', 'source_file', 'source_row')
SEAT_RE = re.compile(r'(?<!\d)(\d{1,2})\s*(?:chỗ|chỗ|cho\b|ghế|ghe\b)', re.IGNORECASE)


def identity(row):
    return ((row.get('source') or '').strip().lower(), (row.get('listing_id') or '').strip())


def attribute_key(row):
    # Seats are missing, so this is a weaker match than the original split rule.
    fields = ('brand', 'model', 'year', 'mileage', 'fuel', 'transmission')
    values = tuple(normalized(row.get(field)) for field in fields)
    try:
        good_mileage = float(row.get('mileage') or 0) > 0
    except ValueError:
        good_mileage = False
    if not all(values) or not good_mileage or values[1] in ('other', 'unknown', 'dongkhac'):
        return None
    return values


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def write_csv(path, records, fields):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(records)


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    for name in ('observations.csv', 'excluded.csv'):
        if sha256_file(SOURCE / name) != manifest['artifacts'][name]:
            raise ValueError('Source manifest mismatch: ' + name)
    ledger_manifest = json.loads((LEDGER / 'manifest.json').read_text(encoding='utf-8'))
    if sha256_file(LEDGER / 'groups.json') != ledger_manifest['artifacts']['groups.json']:
        raise ValueError('Ledger hash mismatch')
    ledger = json.loads((LEDGER / 'groups.json').read_text(encoding='utf-8'))
    known = {identity(entry) for entry in ledger if all(identity(entry))}
    candidates = [row for row in rows(SOURCE / 'excluded.csv')
                  if json.loads(row.get('reasons') or '[]') == ['seats_unknown'] and identity(row) not in known]
    if len(candidates) != 6194 or len({identity(r) for r in candidates}) != 6194:
        raise ValueError('Candidate count or identities differ from initial audit')
    # Index known listing identities from DATA and all recorded local dataset observations.
    image_index, attributes_index, dataset_ids, seen = defaultdict(set), defaultdict(set), [], set()
    paths = [SOURCE / 'observations.csv']
    for folder in sorted(Path('data/ml').iterdir()):
        if not folder.is_dir() or folder.name.startswith('.'):
            continue
        local_manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
        path = folder / 'observations.csv'
        if sha256_file(path) != local_manifest['artifacts']['observations.csv']:
            raise ValueError('Local dataset hash mismatch: ' + str(path))
        paths.append(path)
        dataset_ids.append(folder.name)
    for path in paths:
        for row in rows(path):
            key = identity(row)
            if not all(key) or key not in known:
                continue
            seen.add(key)
            image, attrs = image_key(row), attribute_key(row)
            if image:
                image_index[image].add(key)
            if attrs:
                attributes_index[attrs].add(key)
    counts, brands, models, years, patterns, title_hints = Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    output, match_rows = [], []
    for row in candidates:
        item = {field: row.get(field, '') for field in FIELDS}
        missing = [field for field in ('brand', 'model', 'year', 'trim', 'fuel', 'transmission', 'origin', 'mileage')
                   if not (row.get(field) or '').strip()]
        hints = sorted(set(int(n) for n in SEAT_RE.findall(row.get('title') or '')))
        image, attrs = image_key(row), attribute_key(row)
        image_matches = image_index.get(image, set()) if image else set()
        attr_matches = attributes_index.get(attrs, set()) if attrs else set()
        hints_string = '|'.join(map(str, hints))
        flags = json.loads(row.get('quality_flags') or '[]')
        nonprice_flags = [f for f in flags if 'price' not in str(f).lower()]
        item.update({'missing_fields': '|'.join(missing), 'seat_numbers_in_title_unverified': hints_string,
                     'shared_image_known_count': len(image_matches), 'matching_attributes_known_count': len(attr_matches),
                     'quality_flags': json.dumps(nonprice_flags, ensure_ascii=False),
                     'review_status': 'unverified_seats'})
        output.append(item)
        counts['records'] += 1
        for field in missing:
            counts['missing_' + field] += 1
        if all((row.get(field) or '').strip() for field in ('brand', 'model', 'year')):
            counts['brand_model_year_present'] += 1
        if all((row.get(field) or '').strip() for field in ('brand', 'model', 'year', 'trim')):
            counts['brand_model_year_trim_present'] += 1
        counts['has_image_key'] += bool(image)
        counts['has_attribute_key'] += bool(attrs)
        counts['shared_image_with_known'] += bool(image_matches)
        counts['matching_attributes_with_known'] += bool(attr_matches)
        counts['any_possible_duplicate_with_known'] += bool(image_matches or attr_matches)
        counts['has_seat_number_in_title'] += bool(hints)
        if len(hints) > 1:
            counts['multiple_seat_numbers_in_title'] += 1
        if any(4 <= value <= 9 for value in hints):
            counts['title_mentions_4_to_9'] += 1
        if any(value < 4 or value > 9 for value in hints):
            counts['title_mentions_outside_4_to_9'] += 1
        counts['source_' + row['source']] += 1
        brands[row['brand'] or '(missing)'] += 1
        models[(row['brand'] or '(missing)', row['model'] or '(missing)')] += 1
        years[row['year'] or '(missing)'] += 1
        patterns[tuple(row.get(k) or '' for k in ('brand', 'model', 'year', 'trim'))] += 1
        for value in hints:
            title_hints[str(value)] += 1
        if image_matches or attr_matches:
            match_rows.append({'source': row['source'], 'listing_id': row['listing_id'], 'url': row['url'],
                               'image_matches': json.dumps(sorted(image_matches), ensure_ascii=False),
                               'attribute_matches': json.dumps(sorted(attr_matches), ensure_ascii=False),
                               'note': 'Candidate only: common image or identical attributes may refer to different cars.'})
    OUT.mkdir(parents=True)
    write_csv(OUT / 'review_queue.csv', output, (*FIELDS, 'missing_fields', 'seat_numbers_in_title_unverified',
              'shared_image_known_count', 'matching_attributes_known_count', 'review_status'))
    write_csv(OUT / 'possible_duplicates.csv', match_rows,
              ('source', 'listing_id', 'url', 'image_matches', 'attribute_matches', 'note'))
    write_csv(OUT / 'model_counts.csv', [{'brand': k[0], 'model': k[1], 'count': v} for k, v in models.most_common()],
              ('brand', 'model', 'count'))
    write_csv(OUT / 'configuration_counts.csv', [{'brand': k[0], 'model': k[1], 'year': k[2], 'trim': k[3], 'count': v}
              for k, v in patterns.most_common()], ('brand', 'model', 'year', 'trim', 'count'))
    summary = {'records': len(candidates), 'source_dataset': SOURCE.name,
               'source_observations_sha256': manifest['artifacts']['observations.csv'],
               'source_excluded_sha256': manifest['artifacts']['excluded.csv'],
               'ledger': LEDGER.name, 'known_identity_indexed': len(seen), 'local_dataset_ids': dataset_ids,
               'counts': dict(sorted(counts.items())), 'brands': dict(brands.most_common()),
               'top_models': [{'brand': k[0], 'model': k[1], 'count': v} for k, v in models.most_common(40)],
               'years': dict(sorted(years.items())), 'seat_numbers_in_title': dict(title_hints),
               'configuration_groups': len(patterns),
               'restrictions': ['Price fields were not used for selection or exported; titles and linked pages may mention prices.',
                                'Title seat hints are unverified; no seat values assigned.',
                                'Shared images or equal attributes are potential duplicates, not confirmed identity.',
                                'The attribute key omits seats and uploader, and may generate many false matches.',
                                'Not matching these keys does not prove independence or absence of reposts.',
                                'Descriptions, other images and unrecorded activity were not checked.']}
    write_json(OUT / 'summary.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
