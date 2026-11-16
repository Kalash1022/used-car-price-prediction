"""Notebook helpers using the existing crawler CLI and an isolated workspace."""

import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys

from car_crawler.storage.checkpoint import Checkpoint
from car_price_ml.data import prepare_data
from car_price_ml.quality import read_rows, write_quality


ROOT = Path(__file__).resolve().parents[1]


def run_crawler(workspace, source="bonbanh", max_pages=25, delay=2.0, resume=True):
    if source not in ("bonbanh", "chotot"):
        raise ValueError("Source must be bonbanh or chotot")
    if not isinstance(max_pages, int) or isinstance(max_pages, bool) or not 1 <= max_pages <= 100:
        raise ValueError("Each notebook crawl must be limited to 1-100 URLs")
    if isinstance(delay, bool) or not isinstance(delay, (int, float)) or not math.isfinite(delay) or delay < 2:
        raise ValueError("Delay must be at least 2 seconds")
    workspace = Path(workspace).resolve()
    data_dir = workspace / "data"
    run_id = None
    checkpoint_path = data_dir / "checkpoints" / "crawler.sqlite3"
    if checkpoint_path.is_file():
        checkpoint = Checkpoint(checkpoint_path)
        try:
            previous = next((run for run in checkpoint.list_runs() if run["source"] == source), None)
            if previous:
                if previous["status"] in ("blocked", "unavailable"):
                    raise ValueError("Source was blocked/unavailable. Inspect saved logs and responses before a later manual retry.")
                if resume and previous["status"] in ("paused", "interrupted", "active"):
                    run_id = previous["run_id"]
                elif resume:
                    raise ValueError("Previous snapshot has finished. Set RESUME_LAST=False to explicitly start another snapshot.")
        finally:
            checkpoint.close()
    command = [sys.executable, "-m", "car_crawler", "crawl", "--data-dir", str(data_dir),
               "--max-pages", str(max_pages), "--delay", str(delay)]
    command += ["--resume", run_id] if run_id else ["--source", source]
    print(f"Spider {source}: up to {max_pages} URLs, delay {delay:g}s; progress follows.", flush=True)
    lines = []
    with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace", bufsize=1) as child:
        try:
            for line in child.stdout:
                print(line, end="", flush=True)
                lines.append(line)
            code = child.wait()
        except BaseException:
            if child.poll() is None:
                if os.name == "nt":
                    child.terminate()
                else:
                    child.send_signal(signal.SIGINT)
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
            raise
    summary = None
    for line in reversed(lines):
        try:
            value = json.loads(line)
            if isinstance(value, dict) and value.get("run_id"):
                summary = value
                break
        except ValueError:
            continue
    if code not in (0, 2) or summary is None:
        raise RuntimeError(f"Crawler stopped with exit code {code}; inspect output above.")
    if code == 2:
        print("Có URL lỗi hoặc nguồn bị chặn. Xem log; không tự gọi thêm lượt hoặc vượt kiểm soát truy cập.")
    return {**summary, "exit_code": code, "data_dir": str(data_dir)}


def prepare_workspace(workspace):
    data_dir = Path(workspace).resolve() / "data"
    if not any((data_dir / "raw").glob("*.csv")):
        print("Chưa có snapshot. Chạy ô spider trước.")
        return None
    folder = prepare_data(data_dir)
    report = write_quality(folder)
    print(json.dumps({"dataset_id": folder.name, "accepted": report["accepted"], "excluded": report["excluded"],
                      "excluded_by_reason": report["excluded_by_reason"], "review_flags": report["review_flags"],
                      "coverage": {key: len(report["coverage"][key]) for key in ("brand", "model", "year", "location")}},
                     ensure_ascii=False, indent=2))
    preview = [{key: row[key] for key in ("listing_id", "brand", "model", "year", "mileage", "price", "location")}
               for row in read_rows(folder / "observations.csv")[:5]]
    print(json.dumps(preview, ensure_ascii=False, indent=2))
    print("Báo cáo:", folder / "quality.md")
    return folder
