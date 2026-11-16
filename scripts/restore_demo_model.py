"""Restore inference artifacts embedded in the shared notebook, without running it."""

import argparse
import ast
import base64
import hashlib
import io
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def restore(notebook_path, output_dir):
    document = json.loads(Path(notebook_path).read_text(encoding="utf-8"))
    constants = {}
    for cell in document["cells"]:
        source = "".join(cell.get("source", []))
        if cell.get("cell_type") != "code" or "PAYLOAD_B64 =" not in source:
            continue
        for node in ast.parse(source).body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in ("PAYLOAD_B64", "PAYLOAD_SHA256"):
                        constants[target.id] = ast.literal_eval(node.value)
        break
    if set(constants) != {"PAYLOAD_B64", "PAYLOAD_SHA256"}:
        raise ValueError("Notebook does not contain the expected embedded model")
    payload = base64.b64decode(constants["PAYLOAD_B64"], validate=True)
    if hashlib.sha256(payload).hexdigest() != constants["PAYLOAD_SHA256"]:
        raise ValueError("Notebook payload hash mismatch")
    destination = Path(output_dir).resolve()
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        info = json.loads(archive.read("DEMO_INFO.json"))
        run_id = info["run_id"]
        if not run_id or any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for char in run_id):
            raise ValueError("Invalid embedded run ID")
        model = f"saved_models/{run_id}/bundle.json"
        manifest_path = f"experiments/{run_id}/manifest.json"
        manifest = json.loads(archive.read(manifest_path))
        metadata = (["training_ids.json", "development_predictions.csv"]
                    if run_id.startswith("refit_") else ["splits.json"])
        names = [model, manifest_path] + [f"experiments/{run_id}/{name}" for name in metadata]
        files = {}
        for name in names:
            content = archive.read(name)
            if hashlib.sha256(content).hexdigest() != info["files"].get(name):
                raise ValueError(f"Embedded file hash mismatch: {name}")
            target = destination / name
            if not target.resolve().is_relative_to(destination):
                raise ValueError("Artifact path leaves output directory")
            if target.exists() and target.read_bytes() != content:
                raise ValueError(f"Existing artifact differs: {target}")
            files[target] = content
        if hashlib.sha256(files[destination / model]).hexdigest() != manifest["model_sha256"]:
            raise ValueError("Model hash differs from run manifest")
        for target, content in files.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_bytes(content)
    return {"run_id": run_id, "output_dir": str(destination), "restored_files": len(files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook", type=Path, default=ROOT / "notebooks/Car_Crawler_Visual.ipynb")
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(restore(args.notebook, args.output_dir), indent=2))


if __name__ == "__main__":
    main()
