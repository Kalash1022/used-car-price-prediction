"""Build a self-contained Colab notebook with editable Python source cells."""

import argparse
import hashlib
import json
from pathlib import Path
import pprint
import textwrap

from scripts.export_colab_demo import ROOT, cell
from scripts.export_team_colab import collect_team_files, embedded_archive, setup_source


RUNTIME_ROOT = "/content/car_crawler_team"
CORE_ORDER = ("car_price_ml/models/linear/model.py", "car_price_ml/models/linear/ordinary/model.py",
              "car_price_ml/models/linear/ridge/model.py", "car_price_ml/models/tree/model.py",
              "car_price_ml/models/forest/model.py", "car_price_ml/models/knn/model.py", "car_price_ml/models/baseline/model.py", "car_price_ml/preprocessing.py", "car_price_ml/evaluation.py",
              "car_price_ml/models/serialization.py")
DESCRIPTIONS = {
    "car_price_ml/models/linear/model.py": "Linear Regression: tự tính loss, gradient và cập nhật Batch Gradient Descent bằng NumPy.",
    "car_price_ml/models/linear/ordinary/model.py": "Hồi quy tuyến tính đa biến không điều chuẩn: Ridge bằng 0.",
    "car_price_ml/models/linear/ridge/model.py": "Hồi quy tuyến tính đa biến có điều chuẩn Ridge: hệ số phạt dương.",
    "car_price_ml/models/tree/model.py": "Decision Tree: chọn ngưỡng theo SSE, xây cây đệ quy và điều kiện dừng.",
    "car_price_ml/models/forest/model.py": "Random Forest: bootstrap mẫu, chọn ngẫu nhiên đặc trưng và lấy trung bình nhiều cây.",
    "car_price_ml/models/knn/model.py": "KNN hồi quy: tìm k hàng xóm gần nhất và lấy trung bình giá.",
    "car_price_ml/models/baseline/model.py": "Hai baseline trung vị: toàn Train và theo nhóm, có fallback.",
    "car_price_ml/preprocessing.py": "Tiền xử lý: điền thiếu, chuẩn hóa và mã hóa category; fit chỉ từ Train.",
    "car_price_ml/evaluation.py": "Tự tính MAE, MSE, RMSE, R² và metric theo nhóm.",
    "car_price_ml/training.py": "Huấn luyện, so sánh trên Validation, lưu model và đánh giá theo partition đã cố định.",
    "car_price_ml/cross_validation.py": "Grouped CV: fit preprocessing riêng từng fold, lưu OOF và chọn cấu hình theo MAE.",
    "car_price_ml/data.py": "Chuẩn bị dataset xe cũ 4–9 chỗ, nguồn đóng băng/hash, lý do loại và tuổi xe UTC+7.",
    "car_price_ml/prediction.py": "Kiểm tra input, nạp preprocessing/model đã lưu và dự đoán giá rao bán.",
    "car_crawler/spiders/bonbanh.py": "Spider Bonbanh của dự án: phạm vi URL, parser và retry theo nguồn.",
    "car_crawler/spiders/chotot.py": "Spider Chotot của dự án.",
    "car_crawler/core/engine.py": "Điều phối crawl, checkpoint, lưu raw, xử lý lỗi và dừng nguồn khi bị chặn.",
    "scripts/colab_workspace.py": "Các lệnh chạy spider và quality trong workspace của notebook.",
}


def source_group(name):
    if name in CORE_ORDER:
        return "B. Thuật toán Machine Learning tự cài"
    if name.startswith("car_price_ml/") and Path(name).name not in ("__init__.py", "__main__.py"):
        return "C. Dữ liệu, huấn luyện, đánh giá và dự đoán"
    if name.startswith(("car_crawler/spiders/", "car_crawler/parsers/")) and Path(name).name != "__init__.py":
        return "D. Spider và parser cào dữ liệu"
    if name.startswith("car_crawler/") and Path(name).name not in ("__init__.py", "__main__.py"):
        return "E. Engine crawler, chuẩn hóa và lưu trữ"
    if name.startswith("tests/"):
        return "G. Mã kiểm thử"
    return "F. Scripts, công cụ và tệp package"


def source_cell(name, content):
    # The magic must be the first line; the module body stays plain, editable Python.
    source = f"%%writefile {RUNTIME_ROOT}/{name}\n" + content
    return {"cell_type": "code", "id": "src-" + hashlib.sha256(name.encode()).hexdigest()[:12],
            "metadata": {"project_file": name}, "source": source.splitlines(keepends=True),
            "execution_count": None, "outputs": []}


def build_visual_notebook(files, original_info):
    python = {}
    for name, content in files.items():
        if name.endswith(".py"):
            text = content.decode("utf-8-sig").replace("\r\n", "\n")
            if not text.strip():
                text = "# Package marker.\n"
            python[name] = text if text.endswith("\n") else text + "\n"
    assets = {name: value for name, value in files.items() if not name.endswith(".py") and name != "DEMO_INFO.json"}
    info = {**original_info, "layout": "visible_python_cells",
            "files": {name: hashlib.sha256(content).hexdigest() for name, content in sorted(assets.items())},
            "source_files": {name: hashlib.sha256(content.encode("utf-8")).hexdigest() for name, content in sorted(python.items())}}
    assets["DEMO_INFO.json"] = (json.dumps(info, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    bootstrap = setup_source(embedded_archive(assets)) + textwrap.dedent("""

        import importlib
        import importlib.util

        for name in info['source_files']:
            (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
        sys.dont_write_bytecode = True
        os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

        def refresh_project():
            # Reload edited modules when a demo cell imports them again.
            for name in info['source_files']:
                source = ROOT / name
                compiled = Path(importlib.util.cache_from_source(str(source)))
                if compiled.is_file() and compiled.resolve().is_relative_to(ROOT.resolve()):
                    compiled.unlink()
            importlib.invalidate_caches()
            for name in list(sys.modules):
                if name in ('car_crawler', 'car_price_ml', 'scripts', 'tools', 'tests') or name.startswith(
                        ('car_crawler.', 'car_price_ml.', 'scripts.', 'tools.', 'tests.')):
                    del sys.modules[name]

        print('Tiếp theo: chạy các ô source bên dưới hoặc chọn Run all.')
        print('Số file Python hiển thị trực tiếp:', len(info['source_files']))
        """)
    cells = []

    def add(kind, source):
        cells.append(cell(kind, source, len(cells)))

    add("markdown", f"""
        # Car Crawler + ML — đọc và sửa mã nguồn trực tiếp

        Toàn bộ **{len(python)} file Python** được hiển thị thành các ô code bên
        dưới, có tiêu đề theo từng phần. Mở **Table of contents** bên trái để
        nhảy tới thuật toán, spider hoặc phần demo.

        | Phần | Nội dung |
        | --- | --- |
        | A | Môi trường, thư viện và model đã lưu |
        | B | Linear Regression, Decision Tree, Random Forest, KNN và preprocessing |
        | C | Dataset, chia tập, huấn luyện, CV, đánh giá, dự đoán |
        | D–E | Spider Bonbanh/Chotot, parser, engine, pipeline crawler |
        | F–G | Scripts, công cụ, package và mã kiểm thử |
        | H | Chạy dự đoán, crawl thử và báo cáo chất lượng |

        **Lần đầu:** chọn runtime Python 3/CPU rồi **Runtime → Run all**.
        Notebook sẽ ghi các file source, dự đoán mẫu, crawl thử 25 URL Bonbanh
        với delay 2 giây và xuất quality. Có thể chạy từng ô theo thứ tự.

        **Khi sửa code:** sửa ngay trong ô source, bấm ▶ ô đó để lưu thay đổi,
        rồi chạy lại ô demo tương ứng ở phần H. Ô demo nạp lại module vừa sửa.
        Lưu notebook vào Drive để các thay đổi trong ô code đi cùng bản chia sẻ.
        Sửa chỉ trong bảng Files không tự cập nhật nội dung ô source.

        Model: `{info['run_id']}`; snapshot gốc `{info['source_fingerprint'][:16]}`.
        Notebook tự chứa source/model; người nhận link không phải upload ZIP.
        """)
    add("markdown", """
        ## A. Khởi tạo môi trường

        Ô này chuẩn bị model, requirements và các tệp hỗ trợ. **Mã Python thật
        nằm ở các ô B–G**, mở sẵn để đọc và sửa. Dòng `%%writefile` ở đầu mỗi ô
        lưu phần code bên dưới thành module; việc chạy ô source chỉ ghi file.
        [Tài liệu IPython](https://ipython.readthedocs.io/en/stable/interactive/magics.html#cellmagic-writefile)
        """)
    add("code", bootstrap)
    cells[-1]["metadata"]["cellView"] = "form"
    groups = {}
    for name in python:
        groups.setdefault(source_group(name), []).append(name)
    for title, names in sorted(groups.items()):
        add("markdown", f"## {title}\n\nCác ô bên dưới là nội dung đầy đủ của từng file Python.")
        names.sort(key=lambda name: (CORE_ORDER.index(name) if name in CORE_ORDER else len(CORE_ORDER), name))
        for name in names:
            description = DESCRIPTIONS.get(name, "")
            add("markdown", f"### `{name}`\n\n{description}")
            cells.append(source_cell(name, python[name]))
    add("markdown", """
        ## H. Chạy demo

        Sau khi các ô source đã chạy, dùng các ô dưới đây để thao tác. Việc
        ghi source ở trên không tự chạy các bài kiểm thử, fit model hoặc gọi
        website. Dự đoán dùng model đã lưu; ô spider mới gửi yêu cầu crawl.
        """)
    add("markdown", "### H1. Thông tin xe cần dự đoán")
    sample = json.loads(files["examples/predict_car.json"].decode("utf-8-sig"))
    add("code", "car = " + pprint.pformat(sample, sort_dicts=False, width=85))
    add("markdown", "### H2. Dự đoán giá rao bán\n\nSau khi sửa source, chạy lại ô source đó rồi chạy ô này.")
    add("code", """
        refresh_project()
        from car_price_ml.prediction import predict

        prediction = predict(info['run_id'], car, output_dir=ROOT)
        price = f"{prediction['estimated_asking_price_vnd']:,}".replace(',', '.')
        print('Giá rao bán ước tính:', price, 'VND')
        print('Tuổi xe:', prediction['car_age'], '| Model:', prediction['model'])
        if prediction['unseen_categories']:
            print('Category chưa gặp khi fit:', ', '.join(prediction['unseen_categories']))
        print(json.dumps(prediction, ensure_ascii=False, indent=2))
        """)
    add("markdown", """
        ### H3. Chạy spider

        Chọn nguồn và số URL, bấm ▶. Giữ tối đa 100 URL/lượt, delay ít nhất
        2 giây cùng robots/retry/rate limit và dừng khi nguồn chặn. Tiến trình
        hiện trực tiếp bên dưới. `RESUME_LAST=True` tiếp tục snapshot đang dở
        của runtime; snapshot hoàn tất cần đặt False để chủ động tạo lượt mới.
        Nguồn có thể từ chối IP máy ảo Colab.
        """)
    add("code", """
        #@title Chạy spider của dự án
        SOURCE = 'bonbanh' #@param ["bonbanh", "chotot"]
        MAX_URLS = 25 #@param {type:"integer"}
        DELAY_SECONDS = 2.0 #@param {type:"number"}
        RESUME_LAST = True #@param {type:"boolean"}

        refresh_project()
        from scripts.colab_workspace import run_crawler

        crawl_result = run_crawler(WORKSPACE, source=SOURCE, max_pages=MAX_URLS,
                                   delay=DELAY_SECONDS, resume=RESUME_LAST)
        print(json.dumps(crawl_result, ensure_ascii=False, indent=2))
        """)
    add("markdown", "### H4. Chuẩn bị dữ liệu và xem báo cáo chất lượng\n\nChạy sau khi lượt spider kết thúc.")
    add("code", """
        refresh_project()
        from scripts.colab_workspace import prepare_workspace

        dataset_folder = prepare_workspace(WORKSPACE)
        """)
    add("markdown", "### H5. Tải CSV đã lọc về máy (tùy chọn)")
    add("code", """
        #@title Tải kết quả
        DOWNLOAD_CSV = False #@param {type:"boolean"}

        if DOWNLOAD_CSV and dataset_folder is not None:
            from google.colab import files
            files.download(str(dataset_folder / 'observations.csv'))
        else:
            print('CSV:', str(dataset_folder / 'observations.csv') if dataset_folder else 'chưa có')
        """)
    add("markdown", """
        ### Lưu và chia sẻ

        Chủ notebook mở file này trên Colab một lần, lưu vào Drive và bấm Share.
        Người nhận chỉ mở link và chạy. Source nằm ngay trong các ô B–G; các sửa
        đổi được lưu trong notebook sẽ đi cùng bản chia sẻ. Dữ liệu mới trong
        `workspace/data` thuộc runtime riêng, cần tải/lưu trước khi VM bị xóa.

        Các tệp huấn luyện/đánh giá hiển thị đầy đủ ở phần C. Phần H hiện chạy
        dự đoán, crawl và quality; chưa có ô tự huấn luyện/đánh giá. Dataset,
        split và Test lịch sử của máy phát triển không nằm trong notebook.
        """)
    return {"nbformat": 4, "nbformat_minor": 5,
            "metadata": {"colab": {"name": "Car_Crawler_Visual.ipynb", "provenance": []},
                         "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"},
                         "team_snapshot": {"run_id": info["run_id"], "source_fingerprint": info["source_fingerprint"],
                                           "layout": "visible_python_cells", "visible_python_files": len(python)}},
            "cells": cells}


def export(run_id, artifact_dir, destination):
    files, info = collect_team_files(run_id, artifact_dir)
    document = build_visual_notebook(files, info)
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"notebook": str(destination), "bytes": destination.stat().st_size,
            "visible_python_files": document["metadata"]["team_snapshot"]["visible_python_files"],
            "cells": len(document["cells"]), "run_id": run_id}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--artifact-dir", type=Path, default=ROOT)
    parser.add_argument("--destination", type=Path, default=ROOT / "notebooks" / "Car_Crawler_Visual.ipynb")
    args = parser.parse_args()
    print(json.dumps(export(args.run_id, args.artifact_dir, args.destination), ensure_ascii=True))


if __name__ == "__main__":
    main()
