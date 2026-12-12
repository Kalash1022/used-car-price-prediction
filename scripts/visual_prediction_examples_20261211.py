"""Predict a fixed set of Validation car types for an interpretable demonstration."""
import csv
import json
from pathlib import Path

from car_price_ml.data import sha256_file
from car_price_ml.prediction import predict
from car_price_ml.quality import read_rows

RUN = '20261211T154918_44c9e632'
SOURCE = Path('data/partitions/group-3a65f6f44dbb8282-retrospective-v3/validation.csv')
DATASET = Path('data/ml/used-cars-v1-d35c47b5b4f3a7ac')
FOLDER = Path('examples/visual_cars_20261211')
REPORT = Path('reports/visual_predictions_20261211')
MODELS = [('toyota_vios', 'Toyota', 'Vios'), ('hyundai_accent', 'Hyundai', 'Accent'),
          ('kia_morning', 'Kia', 'Morning'), ('ford_ranger', 'Ford', 'Ranger'),
          ('mazda_cx5', 'Mazda', 'CX5'), ('honda_crv', 'Honda', 'CRV'),
          ('mitsubishi_xpander', 'Mitsubishi', 'Xpander'), ('toyota_fortuner', 'Toyota', 'Fortuner'),
          ('mercedes_glc', 'Mercedes Benz', 'GLC')]
FIELDS = ('condition', 'brand', 'model', 'trim', 'year', 'mileage', 'fuel', 'transmission',
          'body_type', 'engine_capacity_l', 'seats', 'origin', 'location', 'seller_type')


def main():
    manifest = json.loads((SOURCE.parent / 'manifest.json').read_text(encoding='utf-8'))
    if sha256_file(SOURCE) != manifest['artifacts']['validation.csv']:
        raise ValueError('Validation export hash mismatch')
    rows = read_rows(SOURCE)
    split = json.loads((Path('experiments') / RUN / 'splits.json').read_text(encoding='utf-8'))
    if {r['observation_id'] for r in rows} != set(split['partitions']['validation']):
        raise ValueError('Validation export differs from training split')
    persisted = {r['observation_id']: r for r in read_rows(Path('experiments') / RUN / 'validation_predictions.csv')}
    FOLDER.mkdir(parents=True, exist_ok=True)
    REPORT.mkdir(parents=True, exist_ok=True)
    results = []
    for filename, brand, model in MODELS:
        # Fixed deterministic selection; no outcome or price used to select samples.
        candidates = sorted((r for r in rows if r['brand'] == brand and r['model'] == model and
                             all(r[k] for k in ('mileage', 'engine_capacity_l', 'fuel', 'transmission', 'origin'))),
                            key=lambda r: r['observation_id'])
        if not candidates:
            raise ValueError('No complete mileage/engine sample for ' + filename)
        r = candidates[0]
        raw = {k: (r[k] if r[k] != '' else None) for k in FIELDS}
        for k in ('year', 'mileage', 'seats'):
            raw[k] = int(raw[k]) if raw[k] is not None else None
        raw['engine_capacity_l'] = float(raw['engine_capacity_l']) if raw['engine_capacity_l'] is not None else None
        raw['valuation_time'] = r['crawl_time']
        path = FOLDER / (filename + '.json')
        if path.exists():
            raise FileExistsError(path)
        output = predict(RUN, raw)
        actual = int(float(r['price']))
        estimate = output['estimated_asking_price_vnd']
        val_estimate = float(persisted[r['observation_id']]['decision_tree'])
        results.append({'example': filename, 'brand': brand, 'model': model, 'year': raw['year'],
                        'mileage_km': raw['mileage'], 'asking_price_vnd': actual,
                        'predicted_asking_price_vnd': estimate, 'absolute_error_vnd': abs(estimate-actual),
                        'price_difference_vnd': estimate-actual, 'saved_validation_prediction_vnd': val_estimate,
                        'prediction_difference_after_input_normalization_vnd': round(estimate-val_estimate),
                        'unseen_categories': '|'.join(output['unseen_categories']),
                        'observation_id': r['observation_id'], 'example_path': path.as_posix()})
        path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    with (REPORT / 'predictions.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    summary = {'run_id': RUN, 'source': str(SOURCE), 'source_sha256': sha256_file(SOURCE),
               'samples': len(results), 'selection': 'First observation ID per requested model with observed mileage, engine, fuel, transmission and origin; no selection by price or error.',
               'scope': 'Examples from the Validation split used for model selection, not independent Test.',
               'results': results}
    (REPORT / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
