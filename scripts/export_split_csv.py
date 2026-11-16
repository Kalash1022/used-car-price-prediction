"""Export saved partitions as CSV without changing their membership."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from car_price_ml.data import verify_dataset
from car_price_ml.splitting import PARTITIONS, partition_rows


def export_split_csv(split_path, data_dir, output_dir=None):
    split_path = Path(split_path)
    split = json.loads(split_path.read_text(encoding="utf-8"))
    dataset_dir = Path(data_dir) / "ml" / split["dataset_id"]
    dataset = verify_dataset(dataset_dir)
    if dataset["fingerprint"] != split["dataset_fingerprint"]:
        raise ValueError("Split and dataset fingerprints differ")
    source = dataset_dir / "observations.csv"
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames
        rows = list(reader)
    # Validates exact coverage, observation IDs and group separation.
    partitions = partition_rows(rows, split)
    destination = (Path(output_dir) if output_dir else
                   Path(data_dir) / "splits" / split["split_id"])
    payloads, artifacts = {}, {}
    for name in PARTITIONS:
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=columns)
        writer.writeheader()
        writer.writerows(partitions[name])
        content = buffer.getvalue().encode("utf-8-sig")
        payloads[name + ".csv"] = content
        artifacts[name + ".csv"] = {
            "rows": len(partitions[name]),
            "groups": len({row["group_id"] for row in partitions[name]}),
            "sha256": hashlib.sha256(content).hexdigest(),
        }
    manifest = {
        "dataset_id": split["dataset_id"],
        "dataset_fingerprint": dataset["fingerprint"],
        "split_id": split["split_id"],
        "source_csv_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "split_file_sha256": hashlib.sha256(split_path.read_bytes()).hexdigest(),
        "encoding": "utf-8-sig",
        "artifacts": artifacts,
        "verified": {"exact_coverage": True, "disjoint_observation_ids": True,
                     "disjoint_group_ids": True},
    }
    payloads["export_manifest.json"] = (
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    # Refuse to overwrite differing exports; unchanged exports can be repeated.
    for name, content in payloads.items():
        target = destination / name
        if target.exists() and target.read_bytes() != content:
            raise ValueError(f"Existing export differs: {target}")
    destination.mkdir(parents=True, exist_ok=True)
    for name, content in payloads.items():
        target = destination / name
        if not target.exists():
            target.write_bytes(content)
    for name in PARTITIONS:
        with (destination / (name + ".csv")).open(
                encoding="utf-8-sig", newline="") as stream:
            if list(csv.DictReader(stream)) != partitions[name]:
                raise ValueError(f"CSV round-trip mismatch: {name}")
    return destination, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", type=Path, default=Path(
        "experiments/20261111T191159_77defbee/splits.json"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    destination, manifest = export_split_csv(args.split, args.data_dir, args.output_dir)
    print(json.dumps({"output_dir": str(destination.resolve()),
                      "artifacts": manifest["artifacts"],
                      "verified": manifest["verified"]}, indent=2))


if __name__ == "__main__":
    main()
