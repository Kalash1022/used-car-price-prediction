from pathlib import Path
import tempfile
import unittest

from car_crawler.core.rate_limiter import RateLimiter
from car_crawler.core.retry import retry_delay
from car_crawler.storage.checkpoint import Checkpoint
from car_crawler.storage.lock import workspace_lock


class StateAndTimingTests(unittest.TestCase):
    def test_rate_limit_per_host_and_robots_override(self):
        clock = [0.0]
        waits = []

        def sleep(delay):
            waits.append(delay)
            clock[0] += delay

        limiter = RateLimiter(1, clock=lambda: clock[0], sleep=sleep)
        limiter.wait("https://a.test/one")
        limiter.wait("https://b.test/one")
        limiter.wait("https://a.test/two")
        self.assertEqual(waits, [1.0])
        limiter.set_delay("https://a.test/", 3)
        limiter.wait("https://a.test/three")
        self.assertEqual(waits[-1], 3.0)

    def test_retry_after_and_exponential_backoff(self):
        self.assertEqual(retry_delay(0, 0, "5"), 5)
        self.assertGreaterEqual(retry_delay(2, 1, "invalid"), 4)
        self.assertEqual(retry_delay(0, 0, "nan"), 0)

    def test_sqlite_rolls_back_items_and_page_on_enqueue_error(self):
        with tempfile.TemporaryDirectory() as folder:
            state = Checkpoint(Path(folder) / "state.sqlite3")
            try:
                state.create_run("test", "test", {}, [])
                state.connection.execute("INSERT INTO urls(run_id,url,depth,status) VALUES ('test','https://a.test',0,'inflight')")
                state.connection.commit()

                def fail(db):
                    raise RuntimeError("Simulated interruption")

                normalized = {"source": "test", "listing_id": "1"}
                with self.assertRaises(RuntimeError):
                    state.finish_page("test", "https://a.test", [({}, normalized)], add_urls=fail)
                self.assertEqual(state.stats("test")["items"], 0)
                self.assertEqual(state.stats("test")["inflight"], 1)
                state.recover("test")
                self.assertEqual(state.stats("test")["pending"], 1)
            finally:
                state.close()

    def test_single_writer_lock(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "crawler.lock"
            with workspace_lock(path):
                with self.assertRaises(ValueError):
                    with workspace_lock(path):
                        pass
            with workspace_lock(path):
                pass
