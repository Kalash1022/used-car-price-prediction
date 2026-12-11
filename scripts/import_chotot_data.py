"""Copy frozen Chotot raw snapshots and responses from the data-course project.

Source files are read only. Differing destination files are never overwritten.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import shutil

from car_price_ml.data import fingerprint, sha256_file, write_json


def import_data(source_dir=Path("D:/DATA/data"), data_dir=Path("data")):
    source_dir, data_dir = Path(source_dir).resolve(), Path(data_dir).resolve()
    snapshots = sorted((source_dir / "raw").glob("chotot_*.csv"))
    if not snapshots:
        raise ValueError("No Chotot raw snapshots found")
    paths = set(snapshots)
    summary = []
    for path in snapshots:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        if any(row.get("source") != "chotot" for row in rows):
            raise ValueError("Source snapshot contains unexpected sources")
        snapshot_id = path.stem[len("chotot_"):]
        response_dir = source_dir / "raw/responses/chotot" / snapshot_id
        paths.update(path for path in response_dir.rglob("*") if path.is_file())
        summary.append({"snapshot_id": snapshot_id, "raw_observations": len(rows)})

    def describe(path):
        relative = path.relative_to(source_dir).as_posix()
        return relative, {"sha256": sha256_file(path), "bytes": path.stat().st_size}

    with ThreadPoolExecutor(max_workers=12) as pool:
        inventory = dict(pool.map(describe, sorted(paths)))
    # Complete preflight before writing destination files.
    for relative, details in inventory.items():
        target = data_dir / relative
        if target.exists() and sha256_file(target) != details["sha256"]:
            raise ValueError(f"Destination differs; refusing overwrite: {relative}")

    def copy_one(item):
        relative, details = item
        source, target = source_dir / relative, data_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copyfile(source, target)
        if sha256_file(source) != details["sha256"] or sha256_file(target) != details["sha256"]:
            raise ValueError(f"Source changed during import or copy mismatch: {relative}")

    with ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(copy_one, inventory.items()))
    record = {"source_dir": str(source_dir), "snapshots": summary, "files": inventory,
              "source_files_modified": False, "all_copy_hashes_verified": True}
    identifier = "chotot-" + fingerprint(record)[:16]
    destination = data_dir / "imports" / identifier
    destination.mkdir(parents=True, exist_ok=True)
    write_json(destination / "manifest.json", {"import_id": identifier, **record})
    return {"import_id": identifier, "manifest": str(destination / "manifest.json"),
            "snapshots": summary, "files": len(inventory),
            "bytes": sum(item["bytes"] for item in inventory.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path("D:/DATA/data"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    print(json.dumps(import_data(args.source_dir, args.data_dir), indent=2))


if __name__ == "__main__":
    main()
