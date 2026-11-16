import json
from pathlib import Path
import unittest

from car_crawler.core.response import Response
from car_crawler.parsers.common import ParseError
from car_crawler.pipelines.pipeline import Pipeline
from car_crawler.spiders.bonbanh import BonBanhSpider
from car_crawler.spiders.chotot import ChoTotSpider


FIXTURES = Path(__file__).parent / "fixtures"


def fixture(filename, url):
    return Response(url, 200, {"Content-Type": "text/html; charset=utf-8"},
                    (FIXTURES / filename).read_bytes(), fetched_at="2026-10-08T00:00:00+00:00")


class ParserTests(unittest.TestCase):
    def test_bonbanh_nested_pagination_respects_same_host_document_base(self):
        spider = BonBanhSpider()
        body = ('<base href="https://bonbanh.com/">'
                '<div class="car-item"><a href="xe-toyota-vios-2022-100">Car</a></div>'
                '<a href="oto/page,3">Next</a>')
        response = Response("https://bonbanh.com/oto/page,2", 200, {}, body.encode())
        self.assertEqual(spider.parse(response).urls,
                         ["https://bonbanh.com/xe-toyota-vios-2022-100", "https://bonbanh.com/oto/page,3"])
        response.body = body.replace("https://bonbanh.com/", "https://outside.example/").encode()
        self.assertNotIn("https://outside.example/xe-toyota-vios-2022-100", spider.parse(response).urls)

    def test_bonbanh_overload_is_a_retryable_notice_not_a_layout_change(self):
        spider = BonBanhSpider()
        response = fixture("bonbanh_overload.html", spider.start_urls[0])
        hint = spider.retry_response(response)
        self.assertIn("overload", hint.reason)
        self.assertEqual(hint.wait, 30)
        response.body = response.body.replace(b'content="30"', b'content="60;url=/oto"')
        self.assertEqual(spider.retry_response(response).wait, 60)
        self.assertIsNone(spider.retry_response(fixture("bonbanh_list.html", spider.start_urls[0])))

    def test_bonbanh_listing_and_detail(self):
        spider = BonBanhSpider()
        result = spider.parse(fixture("bonbanh_list.html", spider.start_urls[0]))
        self.assertEqual(result.urls, ["https://bonbanh.com/xe-toyota-vios-2022-100", "https://bonbanh.com/oto/page,2"])
        result = spider.parse(fixture("bonbanh_detail.html", result.urls[0]))
        accepted, rejected = Pipeline().process(result.items, spider.name)
        self.assertEqual(rejected, [])
        item = accepted[0][1]
        self.assertEqual((item["brand"], item["model"], item["price"], item["mileage"]), ("Toyota", "Vios", 450000000, 30000))
        self.assertEqual((item["fuel"], item["transmission"], item["origin"]), ("gasoline", "automatic", "domestic"))
        self.assertEqual((item["condition"], item["seats"], item["engine_capacity_l"]), ("used", 5, 1.5))
        self.assertEqual(item["posted_at"], "2026-10-08")
        self.assertEqual(item["location"], "Hà Nội")

    def test_chotot_detail_uses_public_id_and_real_mileage(self):
        spider = ChoTotSpider()
        result = spider.parse(fixture("chotot_list.html", spider.start_urls[0]))
        self.assertEqual(result.urls, ["https://xe.chotot.com/mua-ban-oto-ha-noi/100.htm", "https://xe.chotot.com/mua-ban-oto?page=2"])
        detail = spider.parse(fixture("chotot_detail.html", result.urls[0]))
        accepted, rejected = Pipeline().process(detail.items, spider.name)
        self.assertEqual(rejected, [])
        item = accepted[0][1]
        self.assertEqual(item["listing_id"], "100")
        self.assertEqual(item["mileage"], 30000)
        self.assertEqual(item["origin"], "việt nam")
        self.assertEqual(item["seller_type"], "individual")
        self.assertIsNone(item["posted_at"])
        self.assertEqual(accepted[0][0]["posted_at"], "5 phút trước")

    def test_chotot_json_does_not_decode_range_codes_as_kilometres(self):
        payload = {"ads": [{"list_id": 100, "subject": "Car", "price": 450000000, "mfdate": 2022,
                            "mileage": 14, "fuel": 1, "gearbox": 1}]}
        response = Response("https://xe.chotot.com/mua-ban-oto", 200, {"Content-Type": "application/json"}, json.dumps(payload).encode())
        raw = ChoTotSpider().parse(response).items[0]
        self.assertIsNone(raw["mileage_raw"])
        self.assertIsNone(raw["fuel"])
        self.assertIsNone(raw["transmission"])

    def test_layout_change_is_reported(self):
        response = Response("https://bonbanh.com/oto", 200, {}, b"<html><h1>Unexpected layout</h1></html>")
        with self.assertRaises(ParseError):
            BonBanhSpider().parse(response)
