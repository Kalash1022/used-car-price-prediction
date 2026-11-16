# Grouped CV và đối chiếu dữ liệu nguồn

Ngày thực hiện: **12/11/2026, UTC+7**. Các ID dưới đây dùng UTC.

- Dataset: `used-cars-v1-12e09571ff2a2684`, 513 mẫu.
- Run nguồn: `20261111T191159_77defbee`.
- CV chính: **`cv_20261111T235751_fc76964f`**.
- CV lần đầu để đối chiếu: `cv_20261111T235241_fede9717`.
- Audit: **`audit_20261111T235637_4a008407`**.

## 1. Thiết kế CV

Dùng **436 mẫu Train+Validation cũ** làm dữ liệu phát triển. Loại toàn bộ **77 mẫu/nhóm Test cũ** khỏi mọi fold; không đánh giá Test thêm lần nào. CV không thay model mặc định của run nguồn.

Chia 5 fold theo nhóm `(source, listing_id)`, seed 42. Validation có 88/87/87/87/87 mẫu; Train tương ứng có 348/349/349/349/349 mẫu. Mỗi mẫu có đúng một dự đoán OOF cho mỗi cấu hình.

Mỗi cấu hình/fold fit mới imputer/scaler/vocabulary trên Train của fold. Model seed là 42–46 tương ứng fold số 0–4. Grid [cv_candidates.json](../examples/cv_candidates.json) có 9 cấu hình và được cố định trước khi chạy CV.

Chọn bằng MAE gộp trên 436 dự đoán OOF. RMSE/R² gộp được tính trực tiếp từ toàn bộ OOF. Mean/std từng fold dùng trọng số bằng nhau, ddof=0; std không phải khoảng tin cậy.

## 2. Kết quả trên dữ liệu phát triển

MAE/RMSE và mean/std dưới đây tính bằng **triệu đồng**. Tất cả cấu hình có 436 mẫu OOF.

| Cấu hình | OOF MAE | OOF RMSE | OOF R² | MAE fold mean ± std |
| --- | ---: | ---: | ---: | ---: |
| **Tree depth 8, leaf 2** | **413,036** | **890,365** | **0,6611** | **412,849 ± 112,530** |
| Tree depth 6, leaf 5 | 465,710 | 913,218 | 0,6435 | 465,555 ± 96,927 |
| Forest depth 10, leaf 1 | 496,544 | 902,005 | 0,6522 | 496,267 ± 95,367 |
| Forest depth 10, leaf 2 | 520,247 | 942,302 | 0,6204 | 519,964 ± 88,921 |
| Forest depth 6, leaf 3 | 606,022 | 1.029,634 | 0,5468 | 605,762 ± 89,688 |
| Linear Ridge 0,01 | 625,734 | 1.023,468 | 0,5522 | 625,564 ± 54,938 |
| Linear Ridge 0 | 626,300 | 1.023,051 | 0,5526 | 626,048 ± 60,175 |
| Trung vị theo nhóm | 785,190 | 1.554,956 | -0,0337 | 785,015 ± 149,663 |
| Trung vị toàn bộ Train fold | 851,011 | 1.640,656 | -0,1508 | 850,853 ± 156,616 |

Tree depth 8/leaf 2 được chọn trong grid này, giảm MAE OOF **47,40%** so với baseline theo nhóm. MAE của năm fold lần lượt khoảng **494,630 / 469,945 / 253,228 / 305,592 / 540,848** triệu đồng, cho thấy kết quả thay đổi đáng kể giữa các phần dữ liệu.

Đây là kết quả phục vụ chọn cấu hình trên dữ liệu phát triển, chưa phải kết quả Test độc lập mới. Không so trực tiếp con số này với MAE Test của thực nghiệm 001 để kết luận mô hình đã tốt hơn. Model mặc định của run 001 vẫn là Random Forest.

Cả hai cấu hình Linear Regression đều chưa đạt tolerance hội tụ sau 10.000 bước trong cả năm fold. Số dự đoán OOF không dương là 63 với Ridge 0 và 56 với Ridge 0,01; tất cả được giữ nguyên khi tính metric.

## 3. Đối chiếu 35 cờ kilomet thấp

Đối chiếu dựa trên quy tắc cố định: xe từ hai năm tuổi và kilomet dưới 1.000. Không dùng giá hoặc sai số model để quyết định mẫu cần đối chiếu.

| Kết quả | Số mẫu |
| --- | ---: |
| Có cờ cần rà soát | 35 |
| Dataset khớp raw đã đóng phiên bản | 35 |
| Dataset khớp HTML cùng URL/ID/thời điểm | 35 |
| Nguồn ghi kilomet bằng 0 | 27 |
| Nguồn ghi kilomet thấp khác 0 | 8 |
| Tự động sửa/loại khỏi dataset | 0 |
| Còn cần xác minh kilomet thực tế | 35 |

Ví dụ tin `6620496` vẫn là **25 Km** trong dataset, raw và HTML. Các giá trị thấp khác gồm 20, 30, 130, 150, 500 và 690 Km. Không nhân các số này với 1.000; số 0 được giữ riêng với kilomet thiếu.

Kết quả xác nhận việc trích xuất nhất quán với nguồn. Nó chưa xác nhận quãng đường thực tế của xe hoặc nguyên nhân người bán ghi 0. Chứng cứ CSV/HTML/metadata đã được sao chép vào audit và ghi hash; việc crawler xuất lại raw hoặc thay response sau này không sửa được audit đã lưu.

Chi tiết: [báo cáo audit](../data/audits/audit_20261111T235637_4a008407/report.md), [danh sách truy vết](../data/audits/audit_20261111T235637_4a008407/low_mileage.csv), [manifest chứng cứ](../data/audits/audit_20261111T235637_4a008407/manifest.json).

## 4. Kiểm tra tái lập và hồi quy

- **81 kiểm thử toàn bộ thành công**: 67 cũ, 9 CV và 5 audit mới.
- Nhóm không chồng giữa Train/Validation từng fold; Test nguồn bị loại.
- Thay đổi toàn bộ giá/brand/km trong Test nguồn không làm thay đổi bất kỳ model CV, preprocessing, OOF hoặc metric nào.
- Thay đổi Validation của một fold không làm thay đổi phần fit của fold đó.
- Khôi phục đủ **45 model** và đối chiếu **3.924 dự đoán OOF** với CSV đã lưu.
- Hai lần CV độc lập có cùng **49 artifact** giống từng byte, gồm 45 model cùng preprocessing, folds.json, candidates.json, metrics.json và oof_predictions.csv. Manifest/timestamp/thời gian chạy và báo cáo chứa CV ID khác nhau được ghi riêng.
- Audit giữ nguyên dataset, phát hiện được HTML sai thời điểm/khác giá trị, file thiếu/hỏng và chứng cứ bị sửa.
- Model/split của run 001 không đổi; dự đoán ví dụ vẫn là **496.038.098 VND**. Test cũ vẫn chỉ có một lần đánh giá.

Bằng chứng: [reproducibility.json](../experiments/cv_20261111T235751_fc76964f/reproducibility.json).

## 5. Lệnh chạy và artifact

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml cross-validate --run-id 20261111T191159_77defbee --folds 5 --seed 42 --config examples/cv_candidates.json
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-cv --cv-id cv_20261111T235751_fc76964f
& '.\.venv\Scripts\python.exe' -m car_price_ml audit-data --dataset-id used-cars-v1-12e09571ff2a2684
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-audit --audit-id audit_20261111T235637_4a008407
```

Các lần chạy mới tạo ID mới. Artifact chính:

- [Báo cáo CV](../experiments/cv_20261111T235751_fc76964f/report.md), [metrics theo fold/nhóm](../experiments/cv_20261111T235751_fc76964f/metrics.json), [OOF predictions](../experiments/cv_20261111T235751_fc76964f/oof_predictions.csv).
- [Fold và nhóm Test bị loại](../experiments/cv_20261111T235751_fc76964f/folds.json), [cấu hình đầy đủ](../experiments/cv_20261111T235751_fc76964f/candidates.json), [manifest CV](../experiments/cv_20261111T235751_fc76964f/manifest.json).
- `experiments/<cv_id>/fold_models/`: model và preprocessing của từng cấu hình/fold.

Hướng dẫn interface và JSON config: [ML_CV.md](ML_CV.md). data/ và experiments/ được gitignore; báo cáo này lưu trong repo, các artifact được giữ cục bộ.

## 6. Việc kế tiếp

Chưa refit ứng viên được chọn trên toàn bộ dữ liệu phát triển hoặc đánh giá nó trên Test mới. Cần bổ sung luồng refit có cấu hình nguồn rõ ràng và tập đánh giá độc lập gồm nhóm mới, không nằm trong 513 nhóm đã dùng. Không chia ngẫu nhiên lại dữ liệu cũ rồi coi phần Test mới là chưa xem.

Tiếp tục mở rộng độ phủ, xem xét bằng chứng xe đăng lại khác ID và xác minh các giá trị kilomet đáng ngờ khi có nguồn bổ sung. Giữ nguyên raw và audit; mọi chỉnh sửa dữ liệu cần có căn cứ và dataset version mới. Time split cần lịch sử đủ rộng hơn các snapshot hiện tại.
