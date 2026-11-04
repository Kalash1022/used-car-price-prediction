from unittest.mock import MagicMock
import unittest

import requests

from car_crawler.config.settings import Settings
from car_crawler.core.downloader import Downloader, DownloadError, TemporaryUnavailable
from pathlib import Path
from car_crawler.spiders.bonbanh import BonBanhSpider


def response(status=200, headers=None, body=b"<html>OK</html>"):
    result = MagicMock()
    result.__enter__.return_value = result
    result.status_code = status
    result.headers = headers or {"Content-Type": "text/html; charset=utf-8"}
    result.encoding = "utf-8"
    result.iter_content.return_value = [body]
    return result


class DownloaderTests(unittest.TestCase):
    def test_http_200_overload_waits_and_then_returns_recovered_page(self):
        body = (Path(__file__).parent / "fixtures/bonbanh_overload.html").read_bytes()
        first = response(body=body)
        session = MagicMock()
        session.get.side_effect = [first, response()]
        waits = []
        spider = BonBanhSpider()
        downloader = Downloader(Settings(delay=0, backoff=0, retries=1), spider.allowed_hosts, session, waits.append)
        try:
            result = downloader._request(spider.start_urls[0], spider.retry_response)
            self.assertEqual(result.body, b"<html>OK</html>")
            self.assertEqual(waits, [30])
            self.assertEqual(session.get.call_count, 2)
            first.close.assert_called_once()
        finally:
            downloader.close()

    def test_persistent_overload_stops_after_shared_retry_budget(self):
        body = (Path(__file__).parent / "fixtures/bonbanh_overload.html").read_bytes()
        session = MagicMock()
        # HTTP 503 consumes the first retry; overload consumes the second.
        session.get.side_effect = [response(503), response(body=body), response(body=body)]
        waits = []
        spider = BonBanhSpider()
        downloader = Downloader(Settings(delay=0, backoff=0, retries=2), spider.allowed_hosts, session, waits.append)
        try:
            with self.assertRaises(TemporaryUnavailable) as caught:
                downloader._request(spider.start_urls[0], spider.retry_response)
            self.assertEqual(caught.exception.response.body, body)
            self.assertEqual(session.get.call_count, 3)
            self.assertEqual(waits, [0, 30])
        finally:
            downloader.close()
    def test_timeout_is_retried_and_eventually_reported(self):
        session = MagicMock()
        session.get.side_effect = [requests.Timeout("slow"), response()]
        waits = []
        downloader = Downloader(Settings(delay=0, backoff=0, retries=1), ["example.test"], session, waits.append)
        try:
            self.assertEqual(downloader._request("https://example.test/car").status, 200)
            self.assertEqual(session.get.call_count, 2)
            session.get.side_effect = requests.Timeout("still slow")
            with self.assertRaises(DownloadError):
                downloader._request("https://example.test/car")
            self.assertEqual(session.get.call_count, 4)
        finally:
            downloader.close()

    def test_429_honors_retry_after_and_closes_response(self):
        first = response(429, {"Retry-After": "5"})
        session = MagicMock()
        session.get.side_effect = [first, response()]
        waits = []
        downloader = Downloader(Settings(delay=0, backoff=0, retries=1), ["example.test"], session, waits.append)
        try:
            self.assertEqual(downloader._request("https://example.test/car").status, 200)
            self.assertEqual(waits, [5.0])
            first.close.assert_called_once()
        finally:
            downloader.close()
