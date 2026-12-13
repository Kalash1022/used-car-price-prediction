# Huấn luyện Bonbanh + Chợ Tốt — 23/11/2026

Run `20261123T135027_24cfd1c2`; dataset `used-cars-v1-babcd287eed6c509`; split `group-35b06d21daeb4ade`.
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

| Tệp trong data/partitions/group-35b06d21daeb4ade/ | Số dòng | Mục đích |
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
| Global median | 867.38 | 342.02 | 549.58 | -0.0008 |
| Grouped median | 732.81 | 354.25 | 566.61 | -0.0638 |
| Linear GD | 478.43 | 487.69 | 694.00 | -0.5960 |
| Decision Tree | 519.11 | 265.87 | 477.71 | 0.2438 |
| Random Forest | 415.38 | 285.86 | 480.67 | 0.2344 |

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
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261123T135027_24cfd1c2 --input examples/predict_car.json
& '.\.venv\Scripts\python.exe' -m scripts.report_chotot_training
```

Lệnh report chỉ đọc kết quả đã lưu, không chấm lại Test. Dataset, model, kết quả
cục bộ không được mang theo khi clone Git. Chưa commit/push thay đổi đợt này.
Phát triển tiếp: giữ110 nhóm Test mới này như dữ liệu đã xem, build-usage lại,
rà soát dữ liệu/chuẩn hóa danh mục giữa nguồn, bổ sung mẫu Chợ Tốt cho development,
CV chỉ trên development rồi thu một Test thời gian mới sau khi khóa policy.
