"""Summarize the review queue; seat mentions remain unverified hints."""
import csv
from collections import Counter
from pathlib import Path

from car_price_ml.data import sha256_file, write_json

ROOT = Path('reports/missing_seats_audit_20261212')
QUEUE = ROOT / 'review_queue.csv'
SUMMARY = ROOT / 'review_summary.json'
HINTS = ROOT / 'title_hints.csv'


def main():
    if SUMMARY.exists() or HINTS.exists():
        raise FileExistsError('Review summaries already exist')
    with QUEUE.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)
    if len(rows) != 6194:
        raise ValueError('Unexpected queue length')
    status, brands, match_sizes = Counter(), Counter(), Counter()
    unknown_origin, title_hints = 0, []
    for row in rows:
        status[row['mileage_status'] or '(missing)'] += 1
        brands[row['brand'] or '(missing)'] += 1
        if not row['origin'].strip() or row['origin'].strip() == 'đang cập nhật':
            unknown_origin += 1
        count = int(row['matching_attributes_known_count'])
        if count:
            match_sizes['1' if count == 1 else '2-5' if count <= 5 else '>5'] += 1
        if row['seat_numbers_in_title_unverified']:
            title_hints.append(row)
    with HINTS.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(title_hints)
    result = {'source_review_queue_sha256': sha256_file(QUEUE), 'records': len(rows),
              'mileage_status_counts': dict(status), 'unknown_origin_including_placeholder': unknown_origin,
              'brands': dict(brands.most_common()), 'matching_attribute_known_bucket_sizes': dict(match_sizes),
              'title_hint_rows': len(title_hints), 'title_hints_sha256': sha256_file(HINTS),
              'caveat': 'Title hints are unverified and may mention prices; no seat values are assigned.'}
    write_json(SUMMARY, result)
    print('records', len(rows), 'title_hints', len(title_hints), 'unknown_origin', unknown_origin)


if __name__ == '__main__':
    main()
