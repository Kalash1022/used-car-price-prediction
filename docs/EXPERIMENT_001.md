# Thực nghiệm đầu tiên: dự đoán giá rao bán xe cũ

Ngày chạy: **12/11/2026, UTC+7**. Run ID dùng UTC nên bắt đầu bằng `20261111`.

- Dataset: `used-cars-v1-12e09571ff2a2684`.
- Run: `20261111T191159_77defbee`.
- Split: `group-8eb26227aada1c0f`, seed 42.
- Mục tiêu: giá rao bán bằng VND, xe đã qua sử dụng 4–9 chỗ.

## Dữ liệu và phạm vi

734 quan sát từ bốn snapshot Bonbanh -> **513 tin/nhóm hợp lệ**, loại 221 quan sát. Các lý do có thể chồng: `duplicate_listing=32`, `not_used=182`, `seats_out_of_scope=14`.

Độ phủ: **26 hãng, 141 model, 24 năm sản xuất, 18 khu vực**. Hà Nội có 309 mẫu, TP.HCM có 160; tổng 469/513 (**91,4%**). Đây là tập dữ liệu thuận tiện lấy từ Bonbanh, chưa đại diện toàn thị trường.

- 35 mẫu có cờ kilomet thấp ở xe từ hai năm tuổi; giữ nguyên giá trị nguồn.
- `seller_type` thiếu 141/513 (27,5%); không suy ra cá nhân từ việc không tìm thấy salon.
- Dung tích trống 24 mẫu: 23 xe điện không áp dụng, một mẫu thực sự thiếu.
- Snapshot gốc vẫn tạo đúng 7 mẫu từ 9 tin; `25 Km` được giữ nguyên và gắn cờ.

Dataset có manifest/hash, bản sao đầu vào và báo cáo thiếu/trùng/độ phủ. Tái chạy chuẩn bị dữ liệu đã cho manifest, CSV và báo cáo giống từng byte. Chi tiết: [quality.md](../data/ml/used-cars-v1-12e09571ff2a2684/quality.md).

## Cách thực nghiệm

- Chia theo nhóm `(source, listing_id)`: **Train 359 / Validation 77 / Test 77**. Các nhóm không chồng giữa các tập.
- Preprocessing fit trên đúng 359 mẫu Train; có 101 feature. Median/scaler/vocabulary được lưu và dùng lại nguyên trạng.
- Hai baseline trung vị: toàn Train; hãng/model đủ 20 mẫu, fallback hãng đủ 20 rồi toàn Train.
- Linear Regression: Batch Gradient Descent, learning rate 0,03, tối đa 10.000 bước, tolerance 1e-6, Ridge 0.
- CART: max_depth=8, min_samples_leaf=2, xét toàn bộ feature mỗi node.
- Random Forest: 100 cây, bootstrap theo dòng Train, sqrt(số feature) tại mỗi node, max_depth=10, min_samples_leaf=2, seed 42.
- Các thuật toán ML và metric tự cài bằng Python/NumPy. Matplotlib xuất biểu đồ.
- Chạy một bộ cấu hình mặc định, không tìm kiếm hyperparameter trong thực nghiệm này.

## Validation: lựa chọn mô hình

Đơn vị MAE và RMSE: **triệu đồng**. Mỗi dòng có 77 mẫu Validation.

| Mô hình | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Trung vị toàn Train | 726,662 | 1.414,645 | -0,1386 |
| Trung vị theo nhóm | 696,403 | 1.388,958 | -0,0976 |
| Linear Regression | 531,395 | 747,927 | 0,6817 |
| Decision Tree | 420,184 | 774,107 | 0,6591 |
| **Random Forest** | **418,790** | **676,112** | **0,7399** |

Chọn **Random Forest** theo MAE Validation, giảm 39,86% so với baseline theo nhóm. Chênh lệch MAE với Decision Tree chỉ khoảng 1,394 triệu đồng trên 77 mẫu; chưa có kiểm chứng độ ổn định qua nhiều fold.

## Test: đánh giá cấu hình đã cố định

Trước khi mở Test, lưu [evaluation_policy.json](../experiments/20261111T191159_77defbee/evaluation_policy.json), cố định model/hash/split/cấu hình. Model và preprocessing vẫn là artifact fit trên Train; không refit trên Train+Validation trong lần này.

Test đã được đánh giá **một lần**, sau khi lựa chọn bằng Validation. Mỗi dòng có 77 mẫu Test; đơn vị tiền vẫn là triệu đồng.

| Mô hình | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Trung vị toàn Train | 626,494 | 1.078,501 | -0,1249 |
| Trung vị theo nhóm | 585,312 | 1.057,496 | -0,0815 |
| Linear Regression | 514,113 | 734,266 | 0,4786 |
| Decision Tree | 325,658 | 622,376 | 0,6254 |
| **Random Forest đã chọn** | **379,834** | **571,767** | **0,6838** |

Lựa chọn Random Forest được giữ nguyên từ Validation. Bảng ghi đầy đủ việc Decision Tree có MAE Test thấp hơn; không dùng kết quả này để chọn lại model hoặc cấu hình. Run này đã sử dụng Test và không còn là một tập Test chưa xem cho các lần phát triển sau.

## Giới hạn quan sát được

- MAE gần 380 triệu đồng trên Test vẫn lớn; kết quả này chưa đủ chứng minh chất lượng định giá thực tế.
- Linear Regression chưa đạt tolerance hội tụ sau 10.000 bước; có 12 dự đoán không dương trên Validation và 15 trên Test. Những giá trị đó được tính nguyên vào metric, không kẹp về 0. CLI từ chối trả một giá ước lượng không dương.
- Decision Tree có MAE Train 151,294 triệu so với Validation 420,184 triệu, cho thấy khoảng cách đáng kể giữa Train và Validation. Random Forest có MAE Train 384,477 triệu.
- Phân bố giá Train có đuôi dài và nhiều mẫu giá cao. Biểu đồ Validation cho thấy một số xe giá cao bị dự đoán thấp; cần nghiên cứu tiếp bằng dữ liệu phát triển.
- Validation có 15 model và 32 trim chưa xuất hiện trong Train, một khu vực chưa thấy. Các nhóm ít mẫu cần đi kèm số lượng khi diễn giải metric.
- Nhóm hiện chỉ dựa trên source/listing_id; cùng một xe đăng dưới ID khác có thể chưa được gộp. Holdout hiện tại chưa đánh giá tổng quát hóa theo thời gian.

## Lệnh sử dụng

Chạy từ repo trong PowerShell:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml quality --dataset-id used-cars-v1-12e09571ff2a2684
& '.\.venv\Scripts\python.exe' -m car_price_ml train --dataset-id used-cars-v1-12e09571ff2a2684
& '.\.venv\Scripts\python.exe' -m car_price_ml evaluate --run-id 20261111T191159_77defbee
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261111T191159_77defbee --input examples/predict_car.json
```

Train lại tạo run ID mới. Đánh giá mặc định dùng Validation; không cần chạy Test lại để sử dụng model đã lưu.

Input Vios 2019 trong ví dụ cho kết quả **496.038.098 VND**, tuổi xe **7** tại `2026-11-12T00:00:00+07:00`. `trim` và `seller_type` của input chưa thấy trong Train được báo trong kết quả. Đây là ví dụ gọi pipeline, chưa phải xác nhận giá giao dịch của chiếc xe.

## Bằng chứng và artifact

- **67 kiểm thử thành công**, gồm hồi quy crawler, gradient/metric, split, train-only preprocessing, Test-poisoning của cả năm model, split SSE, bootstrap/seed, PNG và save-load.
- [Báo cáo huấn luyện](../experiments/20261111T191159_77defbee/report.md), [metrics Train/Validation](../experiments/20261111T191159_77defbee/metrics.json), [kết quả Test](../experiments/20261111T191159_77defbee/evaluations/test_20261111T191515168033.json).
- [Manifest](../experiments/20261111T191159_77defbee/manifest.json), [model và preprocessing](../saved_models/20261111T191159_77defbee/bundle.json), [kiểm tra trước Test](../experiments/20261111T191159_77defbee/verification.json).
- [Kiểm tra sau Test](../experiments/20261111T191159_77defbee/post_test_verification.json): model/split/selection giữ nguyên từ trước khi mở Test, chỉ có một lần đánh giá Test; khôi phục dự đoán mẫu cho cùng kết quả.
- [Loss](../experiments/20261111T191159_77defbee/training_loss.png), [phân bố giá Train](../experiments/20261111T191159_77defbee/train_price_distribution.png), [chẩn đoán Validation](../experiments/20261111T191159_77defbee/validation_diagnostics.png).

Các thư mục data/, experiments/ và saved_models/ được gitignore; các liên kết artifact ở trên trỏ tới file cục bộ. Báo cáo này lưu trong repo để giữ số liệu và cách diễn giải.

## Việc tiếp theo

Rà soát các cờ dữ liệu với nguồn; mở rộng độ phủ, đặc biệt ngoài Hà Nội/TP.HCM; nhận diện xe đăng lại nếu có bằng chứng. Bổ sung grouped CV với preprocessing fit lại trong từng fold để nghiên cứu cấu hình. Khi đã xem Test của thực nghiệm này, kết luận cho phiên bản phát triển tiếp cần một tập đánh giá độc lập mới, không chồng nhóm; bổ sung đánh giá theo thời gian khi có đủ lịch sử.
