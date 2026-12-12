"""Extract unverified seat-number hints from archived descriptions, without price fields."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from car_price_ml.data import sha256_file, write_json
from scripts.audit_missing_seats_20261212 import SEAT_RE

ROOT = Path('reports/missing_seats_audit_20261212')
RAW = Path('D:/DATA/data/raw/all_sources.csv')


def main():
    csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
    details, output = ROOT / 'description_hints.csv', ROOT / 'description_summary.json'
    if details.exists() or output.exists():
        raise FileExistsError('Description audit already exists')
    inputs = json.loads(Path('reports/data_availability_audit_20261212/summary.json').read_text(encoding='utf-8'))
    reference = next(x for x in inputs['files'] if x['kind'] == 'raw_consolidated')
    if sha256_file(RAW) != reference['sha256']:
        raise ValueError('Raw input changed since previous audit')
    with (ROOT / 'review_queue.csv').open(encoding='utf-8-sig', newline='') as f:
        queue = {(r['source'], r['listing_id']): r for r in csv.DictReader(f)}
    found, counts, records = set(), Counter(), []
    with RAW.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            key = (row.get('source'), row.get('listing_id'))
            if key not in queue:
                continue
            if key in found:
                raise ValueError('Duplicate candidate identity in raw')
            found.add(key)
            try:
                payload = json.loads(row.get('raw_json') or '{}')
            except ValueError:
                counts['invalid_raw_json'] += 1
                continue
            if not isinstance(payload, dict):
                counts['invalid_raw_json_object'] += 1
                continue
            description = str(payload.get('description') or '')
            values = sorted(set(int(n) for n in SEAT_RE.findall(description)))
            attrs = payload.get('attributes_raw') or {}
            if not isinstance(attrs, dict):
                attrs = {}
            if key[0] == 'chotot':
                raw_seat = attrs.get('carseats')
                counts['chotot_carseats_missing'] += raw_seat is None or raw_seat == ''
                counts['chotot_carseats_other'] += raw_seat == 'Khác'
                counts['chotot_carseats_remaining'] += raw_seat not in (None, '', 'Khác')
            counts['nonempty_description'] += bool(description)
            counts['description_mentions_any'] += bool(values)
            counts['description_mentions_4_to_9'] += any(4 <= n <= 9 for n in values)
            counts['description_mentions_outside_4_to_9'] += any(n < 4 or n > 9 for n in values)
            counts['description_multiple_distinct_mentions'] += len(values) > 1
            title = {int(x) for x in queue[key]['seat_numbers_in_title_unverified'].split('|') if x}
            counts['title_description_both_with_different_sets'] += bool(title and values and title != set(values))
            if values:
                records.append({'source': key[0], 'listing_id': key[1], 'url': queue[key]['url'],
                                'description_seat_numbers_unverified': '|'.join(map(str, values)),
                                'title_seat_numbers_unverified': '|'.join(map(str, sorted(title))),
                                'note': 'Mention only; review full context and provenance before using.'})
    if found != set(queue):
        raise ValueError('Raw missing one or more candidate identities')
    with details.open('w', encoding='utf-8-sig', newline='') as f:
        fields = ('source', 'listing_id', 'url', 'description_seat_numbers_unverified', 'title_seat_numbers_unverified', 'note')
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    result = {'raw_sha256': reference['sha256'], 'candidates_matched_raw': len(found), 'counts': dict(counts),
              'output_sha256': sha256_file(details),
              'limitations': ['Regex detects literal digit+seat words only; not all mentions.',
                              'Description can mention a different vehicle, price or irrelevant context; no seat assigned.',
                              'Raw descriptions were not exported; linked pages can change and may contain personal data.',
                              'Cannot establish vehicle or test independence through textual mentions.']}
    write_json(output, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
