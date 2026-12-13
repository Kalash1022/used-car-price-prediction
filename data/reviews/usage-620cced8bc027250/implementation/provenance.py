"""Content-addressed, frozen reviews; they never modify datasets or experiments."""

import hashlib
import json
from pathlib import Path
import tempfile

from car_price_ml.data import SAFE_ID, canonical_json, fingerprint, sha256_file, write_json


def safe_relative(value):
    path = Path(value)
    if path.is_absolute() or path.drive or ".." in path.parts or not path.parts:
        raise ValueError("Unsafe review artifact path")
    return path


def json_bytes(value):
    return (canonical_json(value) + "\n").encode("utf-8")


def load_review(identifier, data_dir, kind, prefix):
    if not isinstance(identifier, str) or not SAFE_ID.fullmatch(identifier) or not identifier.startswith(prefix + "-"):
        raise ValueError("Invalid review/usage ID")
    folder = Path(data_dir).resolve() / "reviews" / identifier
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    recipe = {key: value for key, value in manifest.items() if key not in ("id", "fingerprint")}
    digest = fingerprint(recipe)
    if (manifest.get("schema_version") != 1 or manifest.get("kind") != kind
            or manifest.get("id") != identifier or manifest.get("fingerprint") != digest
            or identifier != prefix + "-" + digest[:16]):
        raise ValueError("Review manifest fingerprint/schema mismatch")
    for name, expected in manifest["artifacts"].items():
        if sha256_file(folder / safe_relative(name)) != expected:
            raise ValueError("Review artifact hash mismatch")
    return folder, manifest


def publish_review(data_dir, kind, prefix, metadata, files):
    recipe = {"schema_version": 1, "kind": kind, **metadata,
              "artifacts": {name: hashlib.sha256(content).hexdigest() for name, content in sorted(files.items())}}
    digest = fingerprint(recipe)
    identifier = prefix + "-" + digest[:16]
    manifest = {**recipe, "id": identifier, "fingerprint": digest}
    root = Path(data_dir).resolve() / "reviews"
    root.mkdir(parents=True, exist_ok=True)
    if (root / identifier).exists():
        return load_review(identifier, data_dir, kind, prefix)[1]
    with tempfile.TemporaryDirectory(prefix=".building-", dir=root) as temporary:
        staging = Path(temporary)
        for name, content in files.items():
            path = staging / safe_relative(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        write_json(staging / "manifest.json", manifest)
        staging.rename(root / identifier)
    return manifest
