"""Create one shareable notebook embedding all project source and a saved model."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import pprint
import textwrap
import zipfile

from scripts.export_colab_demo import ROOT, cell, collect_prediction_files


SOURCE_FOLDERS = ("car_crawler", "car_price_ml", "scripts", "tools", "tests", "docs", "examples")
SOURCE_SUFFIXES = frozenset((".py", ".md", ".txt", ".json", ".html", ".toml", ".yaml", ".yml", ".cfg", ".ini"))


def collect_team_files(run_id, artifact_dir):
    files = collect_prediction_files(run_id, artifact_dir)
    for name in SOURCE_FOLDERS:
        for path in sorted((ROOT / name).rglob("*")):
            if path.is_file() and path.suffix in SOURCE_SUFFIXES and "__pycache__" not in path.parts:
                files[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for path in sorted(ROOT.iterdir()):
        if path.is_file() and (path.suffix in (".py", ".md", ".txt", ".toml") or path.name in ("LICENSE", ".gitignore")):
            files[path.name] = path.read_bytes()
    info = {"schema_version": 1, "purpose": "shared_prediction_and_crawler", "run_id": run_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "files": {name: hashlib.sha256(content).hexdigest() for name, content in sorted(files.items())}}
    info["source_fingerprint"] = hashlib.sha256(json.dumps(info["files"], sort_keys=True).encode()).hexdigest()
    files["DEMO_INFO.json"] = (json.dumps(info, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return files, info


def embedded_archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(files.items()):
            archive.writestr(name, content)
    return stream.getvalue()


def setup_source(payload):
    digest = hashlib.sha256(payload).hexdigest()
    encoded = base64.b64encode(payload).decode("ascii")
    literals = "\n".join("    " + repr(part) for part in textwrap.wrap(encoded, 100))
    return ("#@title 1. Khởi tạo toàn bộ mã nguồn và thư viện\n"
            "# Source/model snapshot is embedded below; no file upload is needed.\n"
            "PAYLOAD_B64 = (\n" + literals + "\n)\n"
            + f"PAYLOAD_SHA256 = {digest!r}\n" + textwrap.dedent("""
        import base64
        import hashlib
        import io
        import json
        import os
        from pathlib import Path
        import subprocess
        import sys
        import zipfile

        if os.name == 'nt' or not Path('/content').is_dir():
            raise RuntimeError('Open this notebook in a Google Colab Python runtime.')
        ROOT = Path('/content/car_crawler_team')
        payload = base64.b64decode(PAYLOAD_B64, validate=True)
        if hashlib.sha256(payload).hexdigest() != PAYLOAD_SHA256:
            raise ValueError('Embedded snapshot hash mismatch')
        ROOT.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            for member in archive.infolist():
                if not (ROOT / member.filename).resolve().is_relative_to(ROOT.resolve()):
                    raise ValueError('Invalid snapshot path')
            archive.extractall(ROOT)
        info = json.loads((ROOT / 'DEMO_INFO.json').read_text(encoding='utf-8'))
        for name, expected in info['files'].items():
            if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
                raise ValueError('Snapshot file hash mismatch: ' + name)
        os.chdir(ROOT)
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        for name in list(sys.modules):
            if name in ('car_crawler', 'car_price_ml', 'scripts') or name.startswith(('car_crawler.', 'car_price_ml.', 'scripts.')):
                del sys.modules[name]
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q',
                        '-r', 'requirements-ml.txt'], check=True)
        WORKSPACE = ROOT / 'workspace'
        WORKSPACE.mkdir(exist_ok=True)
        print('Sẵn sàng:', len(info['files']), 'file | Model:', info['run_id'])
        print('Mã nguồn:', ROOT)
        print('Snapshot:', info['source_fingerprint'][:16])
        print('Python:', sys.version.split()[0])
        """))


def build_notebook(files, info):
    payload = embedded_archive(files)
    sample = json.loads(files["examples/predict_car.json"].decode("utf-8-sig"))
    sections = [
        ("markdown", f"""
        # Car Crawler + ML — notebook dùng chung cho nhóm

        Notebook này mang sẵn **toàn bộ source crawler/ML, scripts, tests/fixtures,
        tài liệu và model Tree đã lưu**. Các file nằm trong snapshot nhúng ở ô 1.
        Chạy trên **Python 3 / CPU**. Người nhận link chỉ cần mở và chạy các ô.

        **Runtime → Run all** sẽ khởi tạo, dự đoán mẫu, crawl thử 25 URL Bonbanh
        và xuất báo cáo chất lượng. Bạn cũng có thể bấm ▶ từng ô; ô spider chạy
        khi bạn thực thi ô 5. Xem tiến trình ngay trong output của ô đó.

        - Source/model snapshot: `{info['source_fingerprint'][:16]}`.
        - Model: `{info['run_id']}`; giá dự đoán là **giá rao bán** xe cũ 4–9 chỗ.
        - Dữ liệu crawl/checkpoint được tạo trong workspace riêng của từng runtime.

        **Chia sẻ:** chủ notebook mở file này trên Colab một lần, lưu vào Drive
        và bấm **Share** gửi link cho nhóm. Source/model đi cùng notebook.
        Mỗi người chạy máy ảo riêng; kết quả crawl trong VM của người này không
        tự xuất hiện trong VM của người khác.
        """),
        ("code", setup_source(payload)),
        ("markdown", """
        ## 2. Xem mã nguồn

        Trong bảng **Files** bên trái, mở `/content/car_crawler_team`:
        `car_crawler/spiders`, `car_crawler/parsers`, `car_price_ml/models`,
        `tests`, `scripts`, `tools` và `docs` đều có sẵn. Ô dưới chỉ hiển thị file,
        bạn có thể sửa đường dẫn để đọc phần khác.
        """),
        ("code", """
        #@title Xem một file mã nguồn
        SOURCE_FILE = 'car_crawler/spiders/bonbanh.py' #@param {type:"string"}
        from IPython.display import Code, display

        selected = (ROOT / SOURCE_FILE).resolve()
        if not selected.is_relative_to(ROOT.resolve()) or not selected.is_file():
            raise ValueError('Choose a source file inside the project')
        display(Code(selected.read_text(encoding='utf-8-sig'), language='python'))
        """),
        ("markdown", """
        ## 3. Thông tin xe muốn dự đoán

        Sửa dictionary rồi chạy lại ô 3 và ô 4. `mileage` dùng km (chưa biết
        dùng `None`), dung tích dùng lít. `valuation_time` có múi giờ UTC+7.
        Giữ `condition='used'`, số chỗ từ 4 đến 9.
        """),
        ("code", "car = " + pprint.pformat(sample, sort_dicts=False, width=85)),
        ("markdown", "## 4. Dự đoán bằng model đã lưu"),
        ("code", """
        from car_price_ml.prediction import predict

        prediction = predict(info['run_id'], car, output_dir=ROOT)
        formatted_price = f"{prediction['estimated_asking_price_vnd']:,}".replace(',', '.')
        print('Giá rao bán ước tính:', formatted_price, 'VND')
        print('Tuổi xe:', prediction['car_age'], '| Model:', prediction['model'])
        if prediction['unseen_categories']:
            print('Category chưa gặp khi fit:', ', '.join(prediction['unseen_categories']))
        print(json.dumps(prediction, ensure_ascii=False, indent=2))
        """),
        ("markdown", """
        ## 5. Chạy spider cào dữ liệu

        Chọn nguồn rồi bấm ▶. Mặc định **25 URL/lượt**, delay **2 giây**; có thể
        tăng tối đa 100 URL/lượt. Giữ robots/retry/rate limit và cơ chế dừng của
        crawler. Nếu nguồn chặn hoặc tạm ngừng, xem log và dừng lượt; không tự
        vượt chặn. Nguồn có thể từ chối IP máy ảo Colab.

        `RESUME_LAST=True` tiếp tục snapshot đang paused/interrupted của nguồn
        đã chọn trong runtime này. Sau khi snapshot hoàn tất, đặt False nếu
        muốn chủ động tạo snapshot mới. Không có vòng lặp crawl tự động.
        """),
        ("code", """
        #@title Chạy spider (1-100 URL, delay >= 2 giây)
        SOURCE = 'bonbanh' #@param ["bonbanh", "chotot"]
        MAX_URLS = 25 #@param {type:"integer"}
        DELAY_SECONDS = 2.0 #@param {type:"number"}
        RESUME_LAST = True #@param {type:"boolean"}

        from scripts.colab_workspace import run_crawler

        crawl_result = run_crawler(WORKSPACE, source=SOURCE, max_pages=MAX_URLS,
                                   delay=DELAY_SECONDS, resume=RESUME_LAST)
        print(json.dumps(crawl_result, ensure_ascii=False, indent=2))
        """),
        ("markdown", """
        ## 6. Chuẩn bị dữ liệu và xem báo cáo chất lượng

        Chỉ thực hiện sau khi lượt spider kết thúc. Giữ xe cũ 4–9 chỗ, ghi rõ
        lý do loại và cờ dữ liệu; kilomet thiếu khác 0, không tự nhân kilomet.
        Ô này xuất dataset dẫn xuất riêng của runtime và in 5 dòng đầu.
        """),
        ("code", """
        from scripts.colab_workspace import prepare_workspace

        dataset_folder = prepare_workspace(WORKSPACE)
        """),
        ("markdown", """
        ## 7. Tải kết quả về máy (tùy chọn)

        Bật lựa chọn bên dưới nếu muốn tải CSV đã lọc. Toàn bộ raw/HTML,
        processed, checkpoint và log của lượt crawl nằm trong `workspace/data`.
        Lưu/download kết quả cần giữ trước khi runtime bị xóa.

        Mã huấn luyện/CV có sẵn để nhóm đọc và phát triển. Notebook này chạy
        dự đoán/crawl/quality; không tự fit hoặc chấm lại Test của model đã lưu.
        Dataset/split/Test/CV lịch sử của máy phát triển không nằm trong snapshot.
        """),
        ("code", """
        #@title Tải CSV đã lọc
        DOWNLOAD_CSV = False #@param {type:"boolean"}

        if DOWNLOAD_CSV:
            from google.colab import files
            if dataset_folder is None:
                print('Chưa có dataset; chạy ô 5 và ô 6 trước.')
            else:
                files.download(str(dataset_folder / 'observations.csv'))
        else:
            print('CSV:', str(dataset_folder / 'observations.csv') if dataset_folder else 'chưa có')
        """),
        ("markdown", """
        ## Phiên bản và chia sẻ

        Notebook là snapshot cố định. Sau khi sửa source/model trên máy phát
        triển, tạo lại notebook bằng `python -m scripts.export_team_colab` với
        `--run-id` rồi cập nhật bản chia sẻ. Những sửa đổi chỉ nằm trong VM
        không tự cập nhật vào notebook đã chia sẻ.

        [Colab FAQ](https://research.google.com/colaboratory/faq.html) giải thích
        cách Share notebook, môi trường runtime riêng và file tạm của máy ảo.
        """),
    ]
    cells = [cell(kind, source, index) for index, (kind, source) in enumerate(sections)]
    # Colab can hide the large embedded payload while retaining its source in the notebook.
    cells[1]["metadata"]["cellView"] = "form"
    return {"nbformat": 4, "nbformat_minor": 5,
            "metadata": {"colab": {"name": "Car_Crawler_Team.ipynb", "provenance": []},
                         "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"},
                         "team_snapshot": {"run_id": info["run_id"], "source_fingerprint": info["source_fingerprint"]}},
            "cells": cells}


def export(run_id, artifact_dir, destination):
    files, info = collect_team_files(run_id, artifact_dir)
    document = build_notebook(files, info)
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"notebook": str(destination), "bytes": destination.stat().st_size,
            "embedded_files": len(files), "source_fingerprint": info["source_fingerprint"], "run_id": run_id}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--artifact-dir", type=Path, default=ROOT)
    parser.add_argument("--destination", type=Path, default=ROOT / "notebooks" / "Car_Crawler_Team.ipynb")
    args = parser.parse_args()
    print(json.dumps(export(args.run_id, args.artifact_dir, args.destination), ensure_ascii=True))


if __name__ == "__main__":
    main()
