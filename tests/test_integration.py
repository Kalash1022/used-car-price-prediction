from collections import Counter
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest

from car_crawler.config.settings import Settings
from car_crawler.core.downloader import Downloader, DownloadError, RobotsDenied
from car_crawler.core.engine import Engine
from car_crawler.core.scheduler import Scheduler
from car_crawler.pipelines.csv_writer import export_combined
from car_crawler.spiders.other_site import JsonLdSpider
from car_crawler.spiders.bonbanh import BonBanhSpider
from car_crawler.core.downloader import TemporaryUnavailable
from car_crawler.core.response import Response
from unittest.mock import MagicMock
from car_crawler.storage.checkpoint import Checkpoint


def product(identifier="100", price=450000000):
    node = {"@context": "https://schema.org", "@type": "Car", "sku": identifier,
            "name": "Toyota Vios", "brand": "Toyota", "model": "Vios", "vehicleModelDate": "2022",
            "mileageFromOdometer": {"value": 30000}, "fuelType": "Xăng", "vehicleTransmission": "AT",
            "offers": {"price": price, "priceCurrency": "VND"}}
    return '<html><meta charset="utf-8"><script type="application/ld+json">' + json.dumps(node, ensure_ascii=False) + "</script></html>"


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)
        self.hits = Counter()
        self.robots_body = "User-agent: *\nDisallow: /private\n"
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                owner.hits[self.path] += 1
                status, body, extra, content_type = 200, "", {}, "text/html; charset=utf-8"
                if self.path == "/robots.txt":
                    body, content_type = owner.robots_body, "text/plain"
                elif self.path == "/cars":
                    body = '<a data-listing href="/listing/100">Car</a><a data-listing href="/listing/100#photos">Duplicate</a><a data-listing href="/retry">Retry duplicate</a><a data-listing href="/invalid">Invalid</a><a data-listing href="/private">Private</a><a data-listing href="/missing">Missing</a><a href="/cars?page=2">2</a>'
                elif self.path == "/cars?page=2":
                    body = product("200")
                elif self.path in ("/listing/100", "/private"):
                    body = product()
                elif self.path == "/retry":
                    if owner.hits[self.path] == 1:
                        status, body, extra = 503, "Unavailable", {"Retry-After": "0"}
                    else:
                        body = product()
                elif self.path == "/invalid":
                    body = product("bad", 0)
                elif self.path == "/blocked":
                    status, body = 403, "Access denied"
                elif self.path == "/captcha":
                    body = "<html><title>Just a moment...</title></html>"
                elif self.path == "/redirect":
                    status, extra = 302, {"Location": "http://localhost:1/outside"}
                elif self.path == "/redirect-private":
                    status, extra = 302, {"Location": "/private"}
                elif self.path == "/large":
                    body = "x" * 10000
                else:
                    status, body = 404, "Not found"
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                for key, value in extra.items():
                    self.send_header(key, value)
                self.end_headers()
                self.wfile.write(body.encode("utf-8"))

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()
        self.root = f"http://127.0.0.1:{self.server.server_port}"
        self.checkpoint = Checkpoint(self.folder / "checkpoint.sqlite3")
        self.settings = Settings(delay=0, backoff=0, retries=1, max_pages=50)

    def tearDown(self):
        self.checkpoint.close()
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()
        self.temp.cleanup()

    def engine(self, run_id="test", start="/cars", settings=None, create=True):
        settings = settings or self.settings
        spider = JsonLdSpider([self.root + start])
        if create:
            self.checkpoint.create_run(run_id, spider.name, settings.to_dict(), list(spider.start_urls))
        return Engine(spider, Downloader(settings, spider.allowed_hosts), self.checkpoint, run_id, settings, self.folder)

    def test_end_to_end_retry_dedup_robots_csv_and_history(self):
        summary = self.engine().run()
        self.assertEqual(summary["items"], 2)
        self.assertEqual(summary["rejected"], 1)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["skipped"], 1)
        self.assertEqual(summary["status"], "completed_with_errors")
        self.assertEqual(self.hits["/retry"], 2)
        self.assertEqual(self.hits["/listing/100"], 1)
        self.assertEqual(self.hits["/private"], 0)
        self.assertEqual(self.hits["/robots.txt"], 1)
        path = self.folder / "processed" / "jsonld_test.csv"
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["price"], "450000000")
        raw_path = self.folder / "raw" / "jsonld_test.csv"
        with raw_path.open(encoding="utf-8-sig", newline="") as handle:
            raw_rows = list(csv.DictReader(handle))
        self.assertEqual(len(raw_rows), 3)
        self.assertTrue(any(row["valid"] == "False" and row["errors"] for row in raw_rows))
        self.engine("second", "/listing/100").run()
        combined = self.folder / "cars_clean.csv"
        export_combined(self.checkpoint, combined)
        with combined.open(encoding="utf-8-sig", newline="") as handle:
            history = list(csv.DictReader(handle))
        self.assertEqual(len(history), 3)
        self.assertEqual({row["snapshot_id"] for row in history}, {"test", "second"})

    def test_resume_recovers_inflight_and_does_not_repeat_finished_seed(self):
        first = self.engine(settings=Settings(delay=0, retries=1, backoff=0, max_pages=1)).run()
        self.assertEqual(first["status"], "paused")
        self.assertEqual(first["items"], 0)
        scheduler = Scheduler(self.checkpoint, "test", JsonLdSpider([self.root + "/cars"]), self.settings)
        claimed = scheduler.next()
        self.assertEqual(claimed[0], self.root + "/listing/100")
        self.checkpoint.close()
        self.checkpoint = Checkpoint(self.folder / "checkpoint.sqlite3")
        resumed = self.engine(create=False).run()
        self.assertEqual(resumed["items"], 2)
        self.assertEqual(self.hits["/cars"], 1)
        self.assertEqual(self.hits["/listing/100"], 1)
        self.checkpoint.retry_failed("test")
        self.engine(create=False).run()
        self.assertEqual(self.hits["/missing"], 2)
        self.assertEqual(self.checkpoint.stats("test")["items"], 2)

    def test_redirect_scope_and_redirect_robots(self):
        spider = JsonLdSpider([self.root + "/cars"])
        downloader = Downloader(self.settings, spider.allowed_hosts)
        try:
            with self.assertRaises(DownloadError):
                downloader.get(self.root + "/redirect")
            with self.assertRaises(RobotsDenied):
                downloader.get(self.root + "/redirect-private")
            self.assertEqual(self.hits["/private"], 0)
        finally:
            downloader.close()

    def test_access_denied_and_challenge_stop_source(self):
        self.assertEqual(self.engine("blocked", "/blocked").run()["status"], "blocked")
        self.assertEqual(self.engine("challenge", "/captcha").run()["status"], "blocked")

    def test_limits_and_conservative_robots(self):
        settings = Settings(delay=0, retries=0, max_bytes=500, max_pages=1)
        self.assertEqual(self.engine("large", "/large", settings).run()["failed"], 1)
        self.robots_body = "<html>Unexpected robots page</html>"
        result = self.engine("robots", "/listing/100", settings).run()
        self.assertEqual(result["skipped"], 1)
        self.assertEqual(self.hits["/listing/100"], 0)

    def test_depth_zero_and_queue_limit(self):
        shallow = self.engine("depth", settings=Settings(delay=0, max_depth=0)).run()
        self.assertEqual(shallow["items"], 0)
        self.assertEqual(self.hits["/listing/100"], 0)
        limited = self.engine("limit", settings=Settings(delay=0, backoff=0, max_urls=2)).run()
        self.assertEqual(limited["items"], 1)
        total_urls = sum(value for key, value in self.checkpoint.stats("limit").items() if key not in ("items", "rejected"))
        self.assertEqual(total_urls, 2)

    def test_exhausted_overload_preserves_queue_raw_response_and_resumes(self):
        body = (Path(__file__).parent / "fixtures/bonbanh_overload.html").read_bytes()
        spider = JsonLdSpider([self.root + "/cars", self.root + "/listing/100"])
        self.checkpoint.create_run("overload", spider.name, self.settings.to_dict(), list(spider.start_urls))
        downloader = MagicMock()
        response = Response(self.root + "/cars", 200, {"Content-Type": "text/html"}, body)
        downloader.get.side_effect = TemporaryUnavailable("Server overload; exhausted retries", response)
        engine = Engine(spider, downloader, self.checkpoint, "overload", self.settings, self.folder)
        summary = engine.run()
        self.assertEqual(summary["status"], "unavailable")
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["pending"], 1)
        self.assertEqual(downloader.get.call_count, 1)
        downloader.close.assert_called_once()
        raw_files = list((self.folder / "raw/responses/jsonld/overload").glob("*.html"))
        self.assertEqual(len(raw_files), 1)
        self.assertEqual(raw_files[0].read_bytes(), body)
        self.checkpoint.retry_failed("overload")
        recovered = self.engine("overload", create=False).run()
        self.assertEqual(recovered["items"], 2)

    def test_all_failed_queue_is_not_marked_complete(self):
        summary = self.engine("failed", "/missing").run()
        self.assertEqual(summary["status"], "completed_with_errors")
        self.assertEqual(summary["failed"], 1)

    def test_redirect_to_homepage_outside_bonbanh_scope_is_failed(self):
        spider = BonBanhSpider()
        for status, expected in ((200, "completed_with_errors"), (403, "blocked")):
            with self.subTest(status=status):
                run_id = f"homepage{status}"
                self.checkpoint.create_run(run_id, spider.name, self.settings.to_dict(), list(spider.start_urls))
                downloader = MagicMock()
                downloader.get.return_value = Response("https://bonbanh.com/", status, {}, b"<html>Homepage</html>")
                summary = Engine(spider, downloader, self.checkpoint, run_id, self.settings, self.folder).run()
                self.assertEqual(summary["status"], expected)
                self.assertEqual(summary["failed"], 1)
                self.assertEqual(summary["items"], 0)
