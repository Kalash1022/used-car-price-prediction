"""Package the frozen CSV datasets described in Group23_ProgressReport.pdf."""

import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

from car_price_ml.data import sha256_file, verify_dataset
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows


ROOT = Path(__file__).resolve().parents[1]
NAME = "Group23_Datasets_ProgressReport"
INITIAL = "used-cars-v1-12e09571ff2a2684"
LATEST = "used-cars-v1-d803ce41bc150544"
ORIGINAL_RUN = "20261111T191159_77defbee"
REFIT_RUN = "refit_20261112T014726_ec981a7e"
HOLDOUT = "holdout_20261112T015107_ae2f3637"
CV = "cv_20261111T235751_fc76964f"


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def csv_bytes(rows, columns):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8-sig")


def build():
    data = ROOT / "data"
    initial_dir, latest_dir = data / "ml" / INITIAL, data / "ml" / LATEST
    initial_manifest, latest_manifest = verify_dataset(initial_dir), verify_dataset(latest_dir)
    original = ROOT / "experiments" / ORIGINAL_RUN
    refit = ROOT / "experiments" / REFIT_RUN
    holdout = data / "holdouts" / HOLDOUT
    original_meta = json.loads((original / "manifest.json").read_text(encoding="utf-8"))
    refit_meta = json.loads((refit / "manifest.json").read_text(encoding="utf-8"))
    holdout_meta = json.loads((holdout / "manifest.json").read_text(encoding="utf-8"))
    if (original_meta["dataset_id"] != INITIAL or refit_meta["dataset_id"] != INITIAL
            or original_meta["dataset_fingerprint"] != initial_manifest["fingerprint"]
            or refit_meta["dataset_fingerprint"] != initial_manifest["fingerprint"]
            or sha256_file(original / "splits.json") != original_meta["split_sha256"]
            or sha256_file(refit / "training_ids.json") != refit_meta["training_ids_sha256"]):
        raise ValueError("Source dataset/split/refit references changed")
    for name, digest in holdout_meta["artifacts"].items():
        if sha256_file(holdout / name) != digest:
            raise ValueError("Frozen holdout artifact changed")
    initial = read_rows(initial_dir / "observations.csv")
    latest = read_rows(latest_dir / "observations.csv")
    split = json.loads((original / "splits.json").read_text(encoding="utf-8"))
    parts = partition_rows(initial, split)
    ids = json.loads((refit / "training_ids.json").read_text(encoding="utf-8"))
    initial_index = {row["observation_id"]: row for row in initial}
    development = [initial_index[identifier] for identifier in ids["observation_ids"]]
    independent = read_rows(holdout / "observations.csv")
    group_ids = lambda rows: {row["group_id"] for row in rows}
    expected_dev = {row["observation_id"] for row in parts["train"] + parts["validation"]}
    if set(ids["observation_ids"]) != expected_dev or len(development) != len(expected_dev):
        raise ValueError("Refit development does not match original Train + Validation")
    historical_test_groups = group_ids(parts["test"]) | group_ids(independent)
    if (group_ids(development) & historical_test_groups
            or group_ids(parts["test"]) & group_ids(independent)):
        raise ValueError("Historical Test groups overlap development or each other")
    known = group_ids(development) | historical_test_groups
    other = [row for row in latest if row["group_id"] not in known]
    if not known.issubset(group_ids(latest)) or len(group_ids(latest)) != len(latest):
        raise ValueError("Latest diagnostic dataset has missing or repeated groups")
    counts = {"initial": len(initial), "clean": len(latest),
              **{key: len(value) for key, value in parts.items()}, "development": len(development),
              "independent_test": len(independent), "other_groups": len(other)}
    if counts != {"initial": 513, "clean": 719, "train": 359, "validation": 77, "test": 77,
                  "development": 436, "independent_test": 100, "other_groups": 106}:
        raise ValueError("Dataset counts no longer match the progress report")
    files, descriptions = {}, {}

    def add_csv(name, rows, columns, purpose):
        files[name] = csv_bytes(rows, columns)
        descriptions[name] = {"rows": len(rows), "purpose": purpose}

    def copy(name, path):
        files[name] = path.read_bytes()

    columns = list(initial[0])
    for key, rows in parts.items():
        add_csv("initial_split/" + key + ".csv", rows, columns, "Original frozen " + key + " partition")
    add_csv("refit/development_436.csv", development, columns, "Original Train + Validation, used for CV/refit")
    copy("refit/independent_test_100.csv", holdout / "observations.csv")
    descriptions["refit/independent_test_100.csv"] = {"rows": 100, "purpose": "Frozen Test used for report section 3.2"}
    copy("processed/bonbanh_clean_719.csv", latest_dir / "observations.csv")
    descriptions["processed/bonbanh_clean_719.csv"] = {"rows": 719, "purpose": "Latest snapshot for coverage and all-sample diagnostics"}
    copy("processed/excluded_304.csv", latest_dir / "excluded.csv")
    descriptions["processed/excluded_304.csv"] = {"rows": len(read_rows(latest_dir / "excluded.csv")), "purpose": "Excluded raw observations, including repeated listings"}
    add_csv("diagnostics/other_groups_106.csv", other, list(latest[0]), "Other groups already scored in diagnostics, not a fresh Test")
    raw_total = 0
    for item in latest_manifest["inputs"]:
        if item["path"].startswith("raw/bonbanh_") and item["path"].endswith(".csv"):
            path = latest_dir / item["archived_path"]
            copy(item["path"], path)
            count = len(read_rows(path))
            raw_total += count
            descriptions[item["path"]] = {"rows": count, "purpose": "Unmodified frozen raw source snapshot"}
    if raw_total != 1023 or descriptions["processed/excluded_304.csv"]["rows"] != 304:
        raise ValueError("Raw/excluded counts differ from report")
    metadata = {"initial_split.json": original / "splits.json",
                "refit_training_ids.json": refit / "training_ids.json",
                "initial_dataset_manifest.json": initial_dir / "manifest.json",
                "latest_dataset_manifest.json": latest_dir / "manifest.json",
                "independent_test_manifest.json": holdout / "manifest.json",
                "independent_test_policy.json": holdout / "policy.json",
                "independent_test_selection.json": holdout / "selection.json"}
    for name, path in metadata.items():
        copy("metadata/" + name, path)
    cv_folder = ROOT / "experiments" / CV
    cv_meta = json.loads((cv_folder / "manifest.json").read_text(encoding="utf-8"))
    if sha256_file(cv_folder / "folds.json") != cv_meta["artifacts"]["folds.json"]:
        raise ValueError("Frozen CV fold plan changed")
    copy("metadata/cv_folds.json", cv_folder / "folds.json")
    # Existing schema documentation accompanies the CSV without creating a new format.
    copy("DATA_SCHEMA.txt", ROOT / "docs/ML_DATA.md")
    files["README.txt"] = """NHÓM 23 — DỮ LIỆU KÈM BÁO CÁO TIẾN ĐỘ

Đề tài: Phân tích và dự đoán giá xe ô tô cũ.
Mã nguồn Colab:
https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing

Gói này tương ứng các bảng số liệu Bonbanh trong Group23_ProgressReport.pdf.
Các tập Chợ Tốt bổ sung sau đó không thuộc các thí nghiệm trong bản PDF này.
CSV có UTF-8 BOM để mở tiếng Việt trong Excel. Giá là VND, quãng đường là km,
dung tích là lít. Ô trống là thiếu dữ liệu, không đồng nghĩa bằng 0.
Xe thuộc phạm vi: đã qua sử dụng, 4–9 chỗ. Nhãn là giá rao bán.

DANH SÁCH TỆP
- raw/: 4 CSV nguồn đóng băng, tổng 1023 quan sát (có lặp tin qua các lượt).
- processed/bonbanh_clean_719.csv: 719 tin hợp lệ của snapshot dùng để thống kê
  độ phủ và chẩn đoán toàn mẫu trong mục 2.1, 3.3 của báo cáo.
- processed/excluded_304.csv: 304 quan sát bị loại, có cột lý do.
- initial_split/train.csv: 359 mẫu Train.
- initial_split/validation.csv: 77 mẫu Validation.
- initial_split/test.csv: 77 mẫu Test ban đầu.
- refit/development_436.csv: 436 mẫu Train + Validation ban đầu, dùng cho CV
  5 phần và fit lại model đã chọn; kế hoạch fold trong metadata/cv_folds.json.
- refit/independent_test_100.csv: 100 nhóm tin Test được chốt riêng, tương ứng
  kết quả MAE 268.265 triệu VND của model refit trong mục 3.2.
- diagnostics/other_groups_106.csv: 106 nhóm còn lại của snapshot719, đã xem
  kết quả qua chẩn đoán; không phải một Test mới chưa xem.
- metadata/: split/ID/policy và manifest gốc để đối chiếu lịch sử.
- DATA_SCHEMA.txt: tài liệu schema/đơn vị/chuẩn hóa của dự án.
- manifest.json: số dòng, vai trò và SHA256 của từng tệp trong gói.

CÁCH HIỂU CÁC TẬP
1. Ba tập initial_split có tổng513 mẫu, không chồng observation/group ID.
2. development436 = train359 + validation77, vì thế không cộng436 lần nữa
   vào513 để tính tổng số xe. Development không chứa Test77 hoặc Test100.
3. Snapshot719 có thể là quan sát mới hơn của cùng group ID so với các tập
   huấn luyện/Test đóng băng. Để đối chiếu từng thí nghiệm, dùng đúng tệp của
   thí nghiệm đó; không tự thay tất cả bằng các dòng mới nhất trong719.
4. Chia nhóm theo source/listing ID; xe đăng lại với ID khác chưa được phát
   hiện hết. Báo cáo có ghi nhận các cặp nghi trùng, không cam kết tách theo VIN.
5. Cả Test77 và Test100 đều đã xem kết quả. Không dùng để điều chỉnh mô hình
   tiếp rồi gọi đó là đánh giá Test mới. Toàn bộ719 chỉ dùng chẩn đoán gộp.
6. Gói dữ liệu để đọc, phân tích và đối chiếu báo cáo. Không bao gồm toàn bộ
   HTML/JSON response, model, môi trường hay lịch sử experiments; CLI kiểm
   tra archive đầy đủ cần các artifact tương ứng của dự án. Notebook Colab
   hiện nhúng source/model mẫu và chưa tự nạp gói này.

CÁCH GỬI GIẢNG VIÊN
Tải Group23_Datasets_ProgressReport.zip lên Google Drive và cấp quyền Người
xem cho giảng viên, gửi link cùng PDF và link Colab. Nếu Assignment cho phép
đính kèm dữ liệu, có thể nộp ZIP cùng Group23_ProgressReport.pdf.
""".encode("utf-8-sig")
    manifest = {"schema_version": 1, "package": NAME, "scope": "Bonbanh datasets matching current progress report",
                "source_dataset_ids": [INITIAL, LATEST], "original_run": ORIGINAL_RUN,
                "refit_run": REFIT_RUN, "holdout_id": HOLDOUT, "counts": {**counts, "raw_observations": raw_total, "excluded": 304},
                "checks": {"original_partitions_disjoint": True, "refit_equals_train_plus_validation": True,
                           "development_disjoint_from_historical_tests": True, "source_artifact_hashes_verified": True},
                "files": {name: {"sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content),
                                  **descriptions.get(name, {})} for name, content in sorted(files.items())}}
    files["manifest.json"] = json_bytes(manifest)
    destination = ROOT / "reports/progress" / NAME
    for name, content in files.items():
        path = destination / name
        if path.exists() and path.read_bytes() != content:
            raise ValueError("Existing package differs; choose a new package version")
    for name, content in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(content)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(NAME + "/" + name, date_time=(2026, 11, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content)
    payload = stream.getvalue()
    # Read the archive back and compare every byte/hash before offering it for upload.
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        for name, content in files.items():
            if archive.read(NAME + "/" + name) != content:
                raise ValueError("ZIP content mismatch")
    target = destination.with_suffix(".zip")
    if target.exists() and target.read_bytes() != payload:
        raise ValueError("Existing ZIP differs; choose a new package version")
    if not target.exists():
        target.write_bytes(payload)
    return {"zip": str(target), "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            "files": len(files), "counts": manifest["counts"], "checks": manifest["checks"]}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
