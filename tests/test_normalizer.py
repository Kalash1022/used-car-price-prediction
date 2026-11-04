import unittest

from car_crawler.pipelines.normalizer import normalize_item, quantity
from car_crawler.pipelines.pipeline import Pipeline
from car_crawler.utils.url import normalize_url


class NormalizerTests(unittest.TestCase):
    def test_vietnamese_prices_and_mileage(self):
        for value, expected in (("450 triệu", 450000000), ("450tr", 450000000), ("450.000.000", 450000000),
                                ("450.000.000 đ", 450000000), ("1,25 tỷ", 1250000000), ("1 tỷ 250 triệu", 1250000000)):
            with self.subTest(value=value):
                self.assertEqual(quantity(value, "price"), expected)
        for value in ("3 vạn", "30,000 km", "30.000 km", "30000 km"):
            with self.subTest(value=value):
                self.assertEqual(quantity(value, "mileage"), 30000)
        for value in ("Liên hệ", "Thỏa thuận", "450-500 triệu", float("nan"), True):
            with self.subTest(value=value):
                self.assertIsNone(quantity(value, "price"))

    def test_invalid_item_does_not_discard_other_items(self):
        good = {"listing_id": "1", "url": "https://example.test/car/1", "year": "2022", "price_raw": "450 triệu", "mileage_raw": "3 vạn"}
        invalid = {**good, "listing_id": "2", "price_raw": "Thỏa thuận"}
        accepted, rejected = Pipeline().process([invalid, good, {**good, "listing_id": "3", "mileage_raw": "-1 km"}], "test")
        self.assertEqual(len(accepted), 1)
        self.assertEqual(len(rejected), 2)

    def test_brand_transmission_and_location(self):
        item = normalize_item({"brand": "TOYOTA", "transmission": "AT", "location": "Tp HCM"})
        self.assertEqual((item["brand"], item["transmission"], item["location"]), ("Toyota", "automatic", "TP Hồ Chí Minh"))

    def test_foreign_currency_distance_and_outside_source_are_rejected(self):
        item = {"listing_id": "1", "url": "https://example.test/car", "year": 2022, "price_raw": 450000000}
        for attributes in ({"currency": "USD"}, {"mileage_raw": 30000, "mileage_unit": "SMI"}):
            accepted, rejected = Pipeline().process([{**item, **attributes}], "test")
            self.assertEqual(len(rejected), 1)
            self.assertEqual(accepted, [])
        accepted, rejected = Pipeline().process([item], "test", scope=lambda url: False)
        self.assertEqual(len(rejected), 1)

    def test_url_scope_normalization(self):
        self.assertEqual(normalize_url("/cars?page=2&utm_source=test#photos", "https://EXAMPLE.test:443"), "https://example.test/cars?page=2")
        for url in ("javascript:alert(1)", "https://user:password@example.test/", "https://example.test:bad/"):
            self.assertIsNone(normalize_url(url))
