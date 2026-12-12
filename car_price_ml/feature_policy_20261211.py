"""Frozen, conservative cleaning and reference inference for new model bundles."""
import json
from pathlib import Path
import re
import unicodedata

from car_crawler.utils.text import fold
from car_price_ml.cleaning_rules_20261211 import (BRAND_ALIASES, LOCATION_ALIASES,
                                                  MODEL_ALIASES, TEXT_FIELDS, UNKNOWN_ORIGIN)

UNSAFE = {'description_conflict_year', 'description_conflict_engine_capacity_l',
          'description_conflict_fuel', 'description_conflict_transmission',
          'description_ambiguous_year', 'description_ambiguous_engine_capacity_l',
          'description_ambiguous_fuel', 'description_ambiguous_transmission',
          'description_suspicious_engine_capacity_l'}
MATCH = ('brand', 'model', 'year', 'trim', 'fuel', 'transmission', 'origin')


def new_policy():
    reference = json.loads((Path(__file__).resolve().parent.parent / 'examples' /
                            'engine_reference_rules_20261211.json').read_text(encoding='utf-8'))
    return {'version': '20261211-v1', 'text_fields': list(TEXT_FIELDS),
            'brand_aliases': dict(BRAND_ALIASES), 'model_aliases': [[*key, value] for key, value in MODEL_ALIASES.items()],
            'location_aliases': dict(LOCATION_ALIASES), 'unknown_origin': sorted(UNKNOWN_ORIGIN),
            'unsafe_flags': sorted(UNSAFE), 'reference_spec': reference}


def apply_policy(row, policy):
    if policy is None:
        return dict(row)
    if policy.get('version') != '20261211-v1':
        raise ValueError('Unsupported feature policy version')
    row = dict(row)
    for field in policy['text_fields']:
        row[field] = unicodedata.normalize('NFC', str(row.get(field) or '')).strip()
    row['brand'] = policy['brand_aliases'].get(row['brand'], row['brand'])
    aliases = {(brand, model): result for brand, model, result in policy['model_aliases']}
    row['model'] = aliases.get((row['brand'], row['model']), row['model'])
    row['location'] = policy['location_aliases'].get(row['location'], row['location'])
    if row['origin'] in policy['unknown_origin']:
        row['origin'] = ''
    if row.get('engine_capacity_l') not in ('', None) or row.get('engine_capacity_status') != 'missing':
        return row
    flags = row.get('quality_flags') or []
    if isinstance(flags, str):
        flags = json.loads(flags)
    if set(flags) & set(policy['unsafe_flags']):
        return row
    key = tuple(str(row.get(field) or '') for field in MATCH)
    rules = [rule for rule in policy['reference_spec']['rules']
             if tuple(str(rule[field]) for field in MATCH) == key]
    if len(rules) != 1:
        return row
    rule = rules[0]
    compact = lambda value: re.sub(r'[^a-z0-9]', '', str(value).casefold())
    title = compact(row.get('title') or '')
    if not all(compact(row[field]) and compact(row[field]) in title for field in ('model', 'year', 'trim')):
        return row
    stated_years = set(re.findall(r'(?<!\d)(?:19|20)\d{2}(?!\d)', str(row.get('title') or '')))
    if stated_years != {str(row['year'])}:
        return row
    if 'hybrid' in title or (rule['origin'] == 'trong nước' and
                             re.search(r'\b(?:nhap khau|import)\b', fold(row.get('title') or ''))):
        return row
    row['engine_capacity_l'] = str(rule['engine_cc'] / 1000)
    row['engine_capacity_status'] = 'known'
    row['engine_capacity_origin'] = 'reference_inference'
    row['engine_reference_id'] = rule['id']
    return row


def apply_rows(rows, policy):
    return [apply_policy(row, policy) for row in rows] if policy is not None else rows
