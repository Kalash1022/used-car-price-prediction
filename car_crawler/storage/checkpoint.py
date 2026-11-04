from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3


def now():
    return datetime.now(timezone.utc).isoformat()


class Checkpoint:
    """SQLite is authoritative; CSV is an atomically regenerated export."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA foreign_keys=ON")
        self.connection.executescript("""
            CREATE TABLE IF NOT EXISTS runs (
                run_id TEXT PRIMARY KEY, source TEXT NOT NULL,
                created_at TEXT NOT NULL, settings TEXT NOT NULL,
                start_urls TEXT NOT NULL, status TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS urls (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL REFERENCES runs(run_id),
                url TEXT NOT NULL, depth INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER NOT NULL DEFAULT 0, error TEXT,
                UNIQUE(run_id, url)
            );
            CREATE INDEX IF NOT EXISTS urls_pending ON urls(run_id, status, sequence);
            CREATE TABLE IF NOT EXISTS items (
                run_id TEXT NOT NULL REFERENCES runs(run_id),
                source TEXT NOT NULL, listing_id TEXT NOT NULL,
                raw TEXT NOT NULL, normalized TEXT NOT NULL,
                PRIMARY KEY(run_id, source, listing_id)
            );
            CREATE TABLE IF NOT EXISTS rejected (
                sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL REFERENCES runs(run_id),
                url TEXT NOT NULL, raw TEXT NOT NULL, errors TEXT NOT NULL
            );
        """)

    def close(self):
        self.connection.close()

    @contextmanager
    def transaction(self):
        with self.connection:
            yield self.connection

    def create_run(self, run_id, source, settings, start_urls):
        with self.transaction() as db:
            db.execute("INSERT INTO runs VALUES (?, ?, ?, ?, ?, 'active')",
                       (run_id, source, now(), json.dumps(settings), json.dumps(start_urls)))

    def get_run(self, run_id):
        row = self.connection.execute("SELECT * FROM runs WHERE run_id=?", (run_id,)).fetchone()
        if row is None:
            raise ValueError(f"Unknown snapshot: {run_id}")
        result = dict(row)
        result["settings"] = json.loads(result["settings"])
        result["start_urls"] = json.loads(result["start_urls"])
        return result

    def list_runs(self):
        return [dict(row) for row in self.connection.execute("SELECT run_id, source, created_at, status FROM runs ORDER BY created_at DESC")]

    def recover(self, run_id):
        with self.transaction() as db:
            db.execute("UPDATE urls SET status='pending' WHERE run_id=? AND status='inflight'", (run_id,))
            db.execute("UPDATE runs SET status='active' WHERE run_id=?", (run_id,))

    def stats(self, run_id):
        statuses = dict(self.connection.execute("SELECT status, count(*) FROM urls WHERE run_id=? GROUP BY status", (run_id,)))
        statuses["items"] = self.connection.execute("SELECT count(*) FROM items WHERE run_id=?", (run_id,)).fetchone()[0]
        statuses["rejected"] = self.connection.execute("SELECT count(*) FROM rejected WHERE run_id=?", (run_id,)).fetchone()[0]
        return statuses

    def set_run_status(self, run_id, status):
        with self.transaction() as db:
            db.execute("UPDATE runs SET status=? WHERE run_id=?", (status, run_id))

    def update_settings(self, run_id, settings):
        with self.transaction() as db:
            db.execute("UPDATE runs SET settings=? WHERE run_id=?", (json.dumps(settings), run_id))

    def retry_failed(self, run_id):
        with self.transaction() as db:
            return db.execute("UPDATE urls SET status='pending', error=NULL WHERE run_id=? AND status='failed'", (run_id,)).rowcount

    def finish_page(self, run_id, url, items=(), rejected=(), status="done", error=None, add_urls=None):
        saved = 0
        with self.transaction() as db:
            for raw, normalized in items:
                saved += db.execute("INSERT OR IGNORE INTO items VALUES (?, ?, ?, ?, ?)",
                                    (run_id, normalized["source"], normalized["listing_id"],
                                     json.dumps(raw, ensure_ascii=False), json.dumps(normalized, ensure_ascii=False))).rowcount
            for raw, errors in rejected:
                db.execute("INSERT INTO rejected(run_id, url, raw, errors) VALUES (?, ?, ?, ?)",
                           (run_id, url, json.dumps(raw, ensure_ascii=False), json.dumps(errors, ensure_ascii=False)))
            if add_urls:
                add_urls(db)
            db.execute("UPDATE urls SET status=?, error=? WHERE run_id=? AND url=?", (status, error, run_id, url))
        return saved

    def iter_items(self, run_id):
        for row in self.connection.execute("SELECT raw, normalized FROM items WHERE run_id=? ORDER BY source, listing_id", (run_id,)):
            yield json.loads(row["raw"]), json.loads(row["normalized"])

    def iter_rejected(self, run_id):
        for row in self.connection.execute("SELECT raw, errors FROM rejected WHERE run_id=? ORDER BY sequence", (run_id,)):
            yield json.loads(row["raw"]), json.loads(row["errors"])
