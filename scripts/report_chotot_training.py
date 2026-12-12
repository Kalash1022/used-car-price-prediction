"""Summarize saved Chotot run results; never rescore its Test or refit models."""

from collections import Counter
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("experiments/.matplotlib").resolve()))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from car_crawler.pipelines.csv_writer import atomic_csv
from car_price_ml.data import sha256_file, verify_dataset, write_json
from car_price_ml.preprocessing import Preprocessor
from car_price_ml.quality import read_rows
from car_price_ml.splitting import partition_rows
from car_price_ml.training import load_run


RUN = "20261123T135027_24cfd1c2"
SPLIT = "group-35b06d21daeb4ade"
HISTORICAL_MODELS = ("global_median", "grouped_median", "linear_regression", "decision_tree", "random_forest")


def report():
    experiment = Path("experiments") / RUN
    metadata, bundle, split = load_run(RUN)
    dataset = Path("data/ml") / metadata["dataset_id"]
    verify_dataset(dataset)
    parts = partition_rows(read_rows(dataset / "observations.csv"), split)
    regenerated = Preprocessor(min_category_count=metadata["config"]["min_category_count"]).fit(parts["train"]).to_dict()
    if regenerated != bundle["preprocessing"]:
        raise ValueError("Preprocessing differs from Train-only fit")
    files = sorted((experiment / "evaluations").glob("test_*.json"))
    if len(files) != 1:
        raise ValueError("Expected the single frozen Test evaluation from this run")
    evaluation = json.loads(files[0].read_text(encoding="utf-8"))
    if evaluation["selected_model"] != metadata["selected_model"] or not metadata["test_evaluated"]:
        raise ValueError("Saved selection/evaluation mismatch")
    folder = Path("data/partitions") / SPLIT
    purposes = json.loads((folder / "purpose_manifest.json").read_text(encoding="utf-8"))
    for name, digest in purposes["csv_sha256"].items():
        if sha256_file(folder / name) != digest:
            raise ValueError("A purpose-specific CSV changed")
    old_model = Path("saved_models/refit_20261112T014726_ec981a7e/bundle.json")
    old_test = Path("experiments/refit_20261112T014726_ec981a7e/evaluations/independent_test.json")
    old_hashes = {str(old_model): sha256_file(old_model), str(old_test): sha256_file(old_test)}
    if (old_hashes[str(old_model)] != "8b34352273fc82ce5fa2240d7c5e5bc063c8850e75c38d0324ce3f0a954396f3"
            or old_hashes[str(old_test)] != "f02eb5771e43ad9e8e60c287908b4b278020f3d3a0f1e2a25122c06f16429d0c"):
        raise ValueError("Historical frozen model/Test differs from previous checkpoint")
    supplements = json.loads(Path("data/enrichments/vehicle_specs_chotot_20261123.json").read_text(encoding="utf-8"))
    summary = {"run_id": RUN, "dataset_id": metadata["dataset_id"], "split_id": SPLIT,
               "purposes": purposes, "selected_model": metadata["selected_model"],
               "metrics": {name: {"validation": metadata["validation_scores"][name]["overall"],
                                  "test": evaluation["scores"][name]["overall"]} for name in HISTORICAL_MODELS},
               "seat_supplement_methods": dict(Counter(e["method"] for e in supplements["entries"].values())),
               "seat_supplements_unresolved": len(supplements["unresolved"]),
               "checks": {"preprocessing_matches_train_only_fit": True,
                          "csv_hashes_match_before_fit_exports": True,
                          "historical_model_and_test_unchanged": True,
                          "test_evaluation_files": 1, "test_rescored_by_this_report": False},
               "model_sha256": metadata["model_sha256"], "test_result_sha256": sha256_file(files[0]),
               "test_result_path": files[0].as_posix(), "historical_sha256": old_hashes,
               "linear_converged": metadata["linear_converged"], "linear_iterations": metadata["linear_iterations"]}
    labels = ["Global median", "Grouped median", "Linear GD", "Decision Tree", "Random Forest"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, partition in zip(axes, ("validation", "test")):
        values = [summary["metrics"][name][partition]["mae_million_vnd"] for name in HISTORICAL_MODELS]
        bars = ax.bar(range(5), values, color=["#8a959e"] * 4 + ["#167d9a"])
        ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
        ax.set_xticks(range(5), labels, rotation=25, ha="right")
        ax.set_title("Validation (109 mixed-source listings)" if partition == "validation" else "Test (110 Chotot listings)")
        ax.set_ylim(0, max(1000, max(values) * 1.15))
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("MAE (million VND)")
    fig.suptitle("Model selected by Validation MAE: Random Forest")
    fig.tight_layout()
    destination = Path("reports/chotot_20261123")
    destination.mkdir(parents=True, exist_ok=True)
    inventory = json.loads(Path("data/imports/chotot_archived_evidence_inventory.json").read_text(encoding="utf-8"))
    by_listing = {row["listing_id"]: row for row in inventory}
    unresolved = [{**row, "title": by_listing[row["listing_id"]]["title"],
                   "url": by_listing[row["listing_id"]]["url"]} for row in supplements["unresolved"]]
    atomic_csv(destination / "seats_unresolved.csv",
               ("listing_id", "brand", "model", "year", "title", "url", "reason"), unresolved)
    recovered = [{"listing_id": key.split(":")[1], "snapshot_id": key.split(":")[2], **entry}
                 for key, entry in supplements["entries"].items()]
    atomic_csv(destination / "seats_supplemented.csv",
               ("listing_id", "snapshot_id", "brand", "model", "year", "seats", "method",
                "source_url", "source_note", "reviewed_on", "not_vin_or_registration_verified"), recovered)
    summary["seat_review_csv_sha256"] = {name: sha256_file(destination / name) for name in
                                         ("seats_unresolved.csv", "seats_supplemented.csv")}
    fig.savefig(destination / "mae_comparison.png", dpi=180)
    plt.close(fig)
    write_json(destination / "summary.json", summary)
    table = "\n".join(f"| {label} | {summary['metrics'][name]['validation']['mae_million_vnd']:.2f} | "
                      f"{summary['metrics'][name]['test']['mae_million_vnd']:.2f} | "
                      f"{summary['metrics'][name]['test']['rmse_million_vnd']:.2f} | "
                      f"{summary['metrics'][name]['test']['r2']:.4f} |" for label, name in zip(labels, HISTORICAL_MODELS))
    text = f"""# Huấn luyện Bonbanh + Chợ Tốt — 23/11/2026

Run `{RUN}`; dataset `{metadata['dataset_id']}`; split `{SPLIT}`.
Mục tiêu: giá rao bán xe đã qua sử dụng 4–9 chỗ. Đơn vị sai số: triệu VND.

## Dữ liệu và bổ sung số chỗ

Sao chép 3 snapshot Chợ Tốt từ D:/DATA: 575 quan sát, 343 tin riêng biệt,
305 tin xe cũ. Đã đối chiếu hash 1237 file (161087693 byte), không sửa nguồn D:/DATA.
Sửa normalizer đọc nhãn attributes_raw.carseats, không coi enum ad.carseats là số chỗ.
51 tin xe cũ vẫn thiếu chỗ sau sửa. Bổ sung 6 tin từ mô tả lưu trữ và 17 tin
từ thông số hãng/nhà phân phối, có URL/ngày/bằng chứng theo raw fingerprint.
28 tin còn thiếu căn cứ được giữ thiếu. Tham chiếu hãng theo dòng xe là suy luận
thông số, chưa xác minh giấy đăng ký/VIN của chính chiếc xe.

Dataset chuẩn `used-cars-v1-516ac1b464ab4de2`: 1598 quan sát raw → 991 tin
đạt phạm vi (719 Bonbanh + 272 Chợ Tốt); 607 quan sát bị loại.
Dataset chuẩn được giữ nguyên. Phiên bản phục vụ thực nghiệm có 730 tin sau
khi tách 177 nhóm Test lịch sử và 84 tin cần rà soát.

| Tệp trong data/partitions/{SPLIT}/ | Số dòng | Mục đích |
| --- | ---: | --- |
| train.csv | 511 | Fit preprocessing và 5 mô hình; 404 Bonbanh + 107 Chợ Tốt |
| validation.csv | 109 | Chọn mô hình theo MAE; 91 Bonbanh + 18 Chợ Tốt |
| test.csv | 110 | Chấm sau khi chốt mô hình; toàn bộ là Chợ Tốt |
| historical_evaluation.csv | 177 | Test lịch sử đã xem, không dùng để fit |
| quarantine.csv | 84 | Kilomet thấp/chưa rõ đơn vị, model thiếu, mâu thuẫn, nghi trùng |
| excluded.csv | 607 | Quan sát raw bị loại, bao gồm quan sát lặp của cùng tin |

Train/Validation/Test không chồng ID/nhóm; tỷ lệ xấp xỉ 70/15/15, seed42.
9 cặp nghi trùng được lưu trong policy; không tự hợp nhất chúng thành một xe.
Việc cách ly/phân tập không dùng giá hoặc lỗi dự đoán. Toàn bộ 719 Bonbanh
đã được chấm trong chẩn đoán trước, nên Test mới chỉ chọn Chợ Tốt chưa chấm.
Hai tin Chợ Tốt đã xem giá khi khám phá cũng không được chọn vào Test.
Đây là holdout nguồn offline, không phải Test tương lai có policy chốt trước crawl.

## Cấu hình chốt trước fit

Python/NumPy tự cài toàn bộ 5 mô hình, không thay phần lõi bằng framework ML.
Preprocessing fit chỉ trên Train; đối chiếu fit lại preprocessing từ đúng CSV Train
cho kết quả cấu hình giống bundle đã lưu. Baseline nhóm tối thiểu20 mẫu, fallback
về hãng rồi toàn Train. Linear GD: learning_rate0.03, 10000 vòng, ridge0.01;
Tree depth8/leaf2; Forest100 cây/depth10/leaf2/max_features=sqrt/seed42.
Cấu hình tại examples/train_chotot_20261123.json. Không tìm siêu tham số trong đợt này.
Đã kiểm tra tải lại cả 5 model khớp dự đoán Validation trước khi publish artifact.

## Kết quả đã lưu

| Mô hình | MAE Validation | MAE Test | RMSE Test | R² Test |
| --- | ---: | ---: | ---: | ---: |
{table}

**Random Forest được chọn bằng Validation**, MAE Test285.86 triệu, RMSE480.67 triệu,
R²0.2344. Tree có MAE Test thấp hơn nhưng không đổi lựa chọn theo Test.
Chấm Test đúng1 lần; báo cáo này chỉ đọc kết quả JSON đã lưu.
Không so trực tiếp với Test100 cũ để kết luận cải thiện vì dữ liệu/quần thể khác.
Linear chưa hội tụ theo tolerance1e-6 sau10000 vòng; có13 dự đoán không dương
trên Validation và23 trên Test, được giữ nguyên trong metric.

![MAE của 5 mô hình](mae_comparison.png)

## Kiểm tra và giới hạn

- Hash nguồn/bản sao, dataset/manifest/archive, CSV và model/split được kiểm tra.
- Preprocessing khớp Train-only; không có nhóm Test lịch sử trong pool730 tin.
- Hash model refit cũ và kết quả Test100 cũ khớp điểm neo; không ghi đè chúng.
- Test mới chỉ có110 tin và thuộc Chợ Tốt; Validation chỉ có18 tin Chợ Tốt.
  Độ lệch giữa nguồn còn lớn, sai số hiện tại chưa đủ để kết luận mô hình đáng tin
  cho mọi dòng xe. Giá mục tiêu là giá rao bán, không phải giá giao dịch.
- Chia nhóm theo source/listing ID, bổ sung dò ứng viên theo ảnh URL/tài khoản/
  thuộc tính và kilomet. Chưa xác minh mọi xe đăng lại; không có nhận dạng ảnh/VIN.
- 28 tin chưa rõ chỗ, 84 tin cách ly và các trường dung tích/trim thiếu vẫn cần
  rà soát. Không tự điền cùng một số chỗ cho mọi SUV/bán tải.
- Không chạy lại unit suite, crawl hay Colab trong đợt này.

Nguồn tham chiếu chi tiết: examples/chotot_seat_references_20261123.json;
sidecar data/enrichments/vehicle_specs_chotot_20261123.json;
manifest import data/imports/chotot-4e1e3f4b25362e2d/manifest.json.
Danh sách23 tin bổ sung tại seats_supplemented.csv; 28 tin chưa đủ căn cứ tại
seats_unresolved.csv (có tiêu đề và URL để kiểm tra cấu hình).
Hash model và kết quả Test mới nằm trong summary.json cùng thư mục báo cáo.

## Sử dụng và bước tiếp theo

Từ D:/ML/car-crawler trong PowerShell:

```powershell
& '.\\.venv\\Scripts\\python.exe' -m car_price_ml predict --run-id {RUN} --input examples/predict_car.json
& '.\\.venv\\Scripts\\python.exe' -m scripts.report_chotot_training
```

Lệnh report chỉ đọc kết quả đã lưu, không chấm lại Test. Dataset, model, kết quả
cục bộ không được mang theo khi clone Git. Chưa commit/push thay đổi đợt này.
Phát triển tiếp: giữ110 nhóm Test mới này như dữ liệu đã xem, build-usage lại,
rà soát dữ liệu/chuẩn hóa danh mục giữa nguồn, bổ sung mẫu Chợ Tốt cho development,
CV chỉ trên development rồi thu một Test thời gian mới sau khi khóa policy.
"""
    (destination / "report.md").write_text(text, encoding="utf-8")
    print(json.dumps({"report": str(destination / "report.md"), "selected_model": metadata["selected_model"],
                      "checks": summary["checks"], "model_sha256": summary["model_sha256"],
                      "test_result_sha256": summary["test_result_sha256"]}, indent=2))


if __name__ == "__main__":
    report()
