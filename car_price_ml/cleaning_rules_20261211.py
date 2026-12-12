"""Conservative, versioned normalization rules for development data.

Apply the same rules to future model inputs after fitting on the derived data.
The historical prediction pipeline intentionally does not import this module.
"""
import unicodedata


BRAND_ALIASES = {'MINI': 'Mini'}
MODEL_ALIASES = {
    ('Hyundai', 'Santa Fe'): 'SantaFe',
    ('Mazda', 'CX 5'): 'CX5', ('Mazda', 'CX-5'): 'CX5',
    ('Honda', 'CR V'): 'CRV', ('Honda', 'CR-V'): 'CRV',
    ('Mercedes Benz', 'C Class'): 'C class',
    ('Mercedes Benz', 'E Class'): 'E class',
    ('Mercedes Benz', 'S Class'): 'S class',
    ('Toyota', 'Corolla altis'): 'Corolla Altis',
    ('VinFast', 'VF 3'): 'VF3',
}
LOCATION_ALIASES = {'Đăk Lăk': 'Đắk Lắk', 'Tp.HCM': 'TP Hồ Chí Minh'}
UNKNOWN_ORIGIN = {'đang cập nhật'}
TEXT_FIELDS = ('brand', 'model', 'trim', 'fuel', 'transmission', 'body_type',
               'origin', 'location', 'seller_type')


def normalize_fields(row):
    """Return a copy and ordered (field, old, new, rule) changes."""
    result, changes = dict(row), []

    def set_field(field, value, rule):
        old = result.get(field) or ''
        if old != value:
            result[field] = value
            changes.append((field, old, value, rule))

    for field in TEXT_FIELDS:
        value = str(result.get(field) or '')
        set_field(field, unicodedata.normalize('NFC', value).strip(), 'unicode_nfc_and_trim')
    brand = result.get('brand') or ''
    set_field('brand', BRAND_ALIASES.get(brand, brand), 'brand_exact_alias')
    brand, model = result.get('brand') or '', result.get('model') or ''
    set_field('model', MODEL_ALIASES.get((brand, model), model), 'brand_model_exact_alias')
    location = result.get('location') or ''
    set_field('location', LOCATION_ALIASES.get(location, location), 'location_exact_alias')
    origin = result.get('origin') or ''
    if origin in UNKNOWN_ORIGIN:
        set_field('origin', '', 'origin_unknown_to_missing')
    return result, changes
