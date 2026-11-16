"""Export current source and one saved run for a user-operated Colab demo."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import pprint
import re
import textwrap
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def cell(kind, source, number):
    result = {"cell_type": kind, "id": f"demo-{number}", "metadata": {},
              "source": textwrap.dedent(source).strip().splitlines(keepends=True)}
    if kind == "code":
        result.update(execution_count=None, outputs=[])
    return result


def notebook(sample):
    sections = [
        ("markdown", """
        # Chạy thử dự đoán giá rao bán xe cũ

        Chạy các ô từ trên xuống. Ô 1 yêu cầu chọn **colab_prediction_demo.zip**
        trên máy của bạn. Chọn runtime **CPU**; thuật toán hiện tại dùng Python/NumPy.
        Sửa thông tin xe ở ô 3 rồi chạy lại ô 4 để xem kết quả.

        Notebook nạp model đã lưu để dự đoán; không huấn luyện hoặc đánh giá lại Test.
        Giá trả về là ước lượng **giá rao bán** cho xe cũ 4–9 chỗ.
        """),
        ("markdown", "## 1. Tải gói ZIP lên Colab"),
        ("code", """
        from google.colab import files
        from pathlib import Path
        import hashlib
        import io
        import json
        import zipfile

        uploaded = files.upload()
        archives = [name for name in uploaded if name.lower().endswith('.zip')]
        if len(archives) != 1:
            raise ValueError('Select exactly one demo ZIP file, then rerun this cell.')
        ROOT = Path('/content/car_price_demo')
        ROOT.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(uploaded[archives[0]])) as archive:
            for member in archive.infolist():
                target = (ROOT / member.filename).resolve()
                if not target.is_relative_to(ROOT.resolve()):
                    raise ValueError('Invalid path in ZIP')
            archive.extractall(ROOT)
        info = json.loads((ROOT / 'DEMO_INFO.json').read_text(encoding='utf-8'))
        for name, expected in info['files'].items():
            if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
                raise ValueError('Package file hash mismatch: ' + name)
        print('Model:', info['run_id'])
        print('Files ready:', len(info['files']))
        """),
        ("markdown", "## 2. Cài thư viện"),
        ("code", """
        import os
        import subprocess
        import sys

        os.chdir(ROOT)
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q',
                        '-r', 'requirements-ml.txt'], check=True)
        import numpy as np
        print('Python:', sys.version.split()[0], '| NumPy:', np.__version__)
        """),
        ("markdown", """
        ## 3. Nhập thông tin xe

        Sửa các giá trị bên dưới rồi chạy ô này. `year` là năm sản xuất,
        `mileage` tính bằng km (dùng `None` nếu chưa biết), `engine_capacity_l`
        tính bằng lít; `valuation_time` là thời điểm định giá có múi giờ.
        Giữ `condition='used'` và số chỗ từ 4 đến 9.
        """),
        ("code", "car = " + pprint.pformat(sample, sort_dicts=False, width=85)),
        ("markdown", "## 4. Chạy dự đoán"),
        ("code", """
        from car_price_ml.prediction import predict

        result = predict(info['run_id'], car, output_dir=ROOT)
        price = f"{result['estimated_asking_price_vnd']:,}".replace(',', '.')
        print('Giá rao bán ước tính:', price, 'VND')
        print('Tuổi xe tại thời điểm định giá:', result['car_age'])
        print('Model:', result['model'])
        if result['unseen_categories']:
            print('Nhóm đầu vào chưa gặp khi fit:', ', '.join(result['unseen_categories']))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        """),
        ("markdown", """
        ## 5. Tải kết quả về máy (tùy chọn)

        Lưu notebook vào Drive nếu muốn giữ lại. Khi runtime bị xóa, các file đã
        tải lên máy ảo cũng mất; mở notebook và tải lại ZIP để chạy phiên mới.
        """),
        ("code", """
        output = ROOT / 'prediction.json'
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        files.download(str(output))
        """),
    ]
    return {"nbformat": 4, "nbformat_minor": 5,
            "metadata": {"colab": {"name": "Colab_Predict_Demo.ipynb", "provenance": []},
                         "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"}},
            "cells": [cell(kind, source, index) for index, (kind, source) in enumerate(sections)]}


def collect_prediction_files(run_id, artifact_dir):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ValueError("Invalid run ID")
    artifact_dir = Path(artifact_dir).resolve()
    experiment = artifact_dir / "experiments" / run_id
    metadata = json.loads((experiment / "manifest.json").read_text(encoding="utf-8"))
    if metadata["run_id"] != run_id:
        raise ValueError("Run ID does not match manifest")
    files = {}
    for package in ("car_crawler", "car_price_ml"):
        for path in sorted((ROOT / package).rglob("*.py")):
            files[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for name in ("requirements.txt", "requirements-ml.txt", "examples/predict_car.json"):
        files[name] = (ROOT / name).read_bytes()
    paths = {artifact_dir / "saved_models" / run_id / "bundle.json": metadata["model_sha256"]}
    if metadata.get("kind") == "cv_refit":
        paths.update({experiment / "training_ids.json": metadata["training_ids_sha256"],
                      experiment / "development_predictions.csv": metadata["development_predictions_sha256"]})
    else:
        paths[experiment / "splits.json"] = metadata["split_sha256"]
    for path, expected in paths.items():
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError("Saved run artifact hash mismatch: " + path.name)
        files[path.relative_to(artifact_dir).as_posix()] = content
    files[f"experiments/{run_id}/manifest.json"] = (experiment / "manifest.json").read_bytes()
    return files


def export(run_id, artifact_dir, destination):
    files = collect_prediction_files(run_id, artifact_dir)
    destination = Path(destination).resolve()
    info = {"schema_version": 1, "purpose": "prediction_only", "run_id": run_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "files": {name: hashlib.sha256(content).hexdigest() for name, content in sorted(files.items())}}
    files["DEMO_INFO.json"] = (json.dumps(info, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    destination.mkdir(parents=True, exist_ok=True)
    archive = destination / "colab_prediction_demo.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for name, content in sorted(files.items()):
            handle.writestr(name, content)
    sample = json.loads(files["examples/predict_car.json"].decode("utf-8-sig"))
    document = destination / "Colab_Predict_Demo.ipynb"
    document.write_text(json.dumps(notebook(sample), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"zip": str(archive), "notebook": str(document), "zip_bytes": archive.stat().st_size,
            "packaged_files": len(files), "run_id": run_id}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--artifact-dir", type=Path, default=ROOT,
                        help="Root containing saved_models and experiments")
    parser.add_argument("--destination", type=Path, default=ROOT.parent / "colab-demo")
    args = parser.parse_args()
    print(json.dumps(export(args.run_id, args.artifact_dir, args.destination), ensure_ascii=True))


if __name__ == "__main__":
    main()
