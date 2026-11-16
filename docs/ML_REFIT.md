# Refit từ CV và đánh giá nhóm tin mới

## Refit ứng viên đã chọn

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml refit --cv-id cv_20261111T235751_fc76964f
```

Lệnh xác minh artifact CV/dataset, lấy đúng cấu hình có pooled OOF MAE thấp nhất đã lưu và fit lại trên toàn bộ Train+Validation nguồn. Test nguồn vẫn bị loại. Không chọn cấu hình lại bằng Test và không có tham số ghi đè candidate trong lệnh refit.

Refit fit mới median/scaler/vocabulary trên development, lưu ứng viên đã chọn cùng hai baseline trung vị để đối chiếu. Artifact mới có ID `refit_...`; run nguồn và CV được giữ lại.

Nếu ứng viên được chọn chính là một baseline, model tương ứng được lưu một lần với đúng tham số CV; số model riêng biệt khi đó có thể là hai.

```text
experiments/<refit_run_id>/
  manifest.json
  training_ids.json
  development_predictions.csv
  report.md
saved_models/<refit_run_id>/
  bundle.json
```

Manifest ghi CV/cấu hình/seed, hash nguồn/model/training IDs, số mẫu fit, phiên bản Python/NumPy và metric development. Metric development là sai số trong mẫu fit, không phải OOF hoặc Test.

Thực nghiệm đã chạy và ID cụ thể: [EXPERIMENT_003.md](EXPERIMENT_003.md).

Kiểm tra khôi phục bằng dữ liệu development và dự đoán JSON:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-refit --run-id REFIT_RUN_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id REFIT_RUN_ID --input examples/predict_car.json
```

`predict` tiếp tục đọc được run cũ và bundle refit mới. `--model` chỉ nhận model có lưu trong run đó. Model mặc định của một refit là ứng viên CV đã chọn.

## Đóng băng chính sách trước thu thập

Chỉ chạy lệnh sau khi bắt đầu một đợt đánh giá mới, trước khi thu thập nhóm Test:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml freeze-holdout --cv-id cv_20261111T235751_fc76964f --target-samples 100
```

Lệnh đóng phiên bản toàn bộ raw hiện có bằng prepare-data, lập danh sách tất cả nhóm đã thấy từ observations và excluded. Vì vậy một tin từng là xe mới/ngoài phạm vi cũng bị loại khỏi Test mới nếu sau đó trở thành used. Manifest dataset cũ, danh sách nhóm và chính sách được lưu ở `data/holdouts/<policy_id>/` với hash.

Chính sách cố định:

- Nguồn Bonbanh, cùng schema/quy tắc chuẩn bị dữ liệu đã đóng băng.
- Xe used 4–9 chỗ và các kiểm tra hợp lệ hiện có.
- Nhóm `(source, listing_id)` chưa có trong dữ liệu đã thấy khi chốt.
- Thời điểm crawl phải sau `frozen_at`.
- Lấy đúng số mẫu đã chốt, theo crawl_time UTC rồi observation_id; không chọn bằng giá hoặc sai số model.
- Cố định CV/candidate/cấu hình để evaluator từ chối model không khớp chính sách.

Rerun freeze-holdout tạo chính sách mới và loại cả nhóm vừa thu được; để tiếp tục đợt hiện tại, dùng lại policy_id đã lưu.

## Thu thập và đóng Test

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --resume 20261112_014050_107560_45ee9f --max-pages 100 --delay 2
& '.\.venv\Scripts\python.exe' -m car_price_ml prepare-data
& '.\.venv\Scripts\python.exe' -m car_price_ml quality --dataset-id DATASET_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml holdout-status --policy-id POLICY_ID --dataset-id DATASET_ID
```

Mỗi lượt tối đa 100 URL, delay ít nhất 2 giây, giữ các kiểm soát truy cập hiện có. Chỉ tiếp tục khi lượt trước đã kết thúc và kiểm tra chất lượng. holdout-status chỉ báo số nhóm hợp lệ mới, không tóm tắt giá/sai số để chọn mẫu.

Khi đủ số mẫu:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml build-holdout --policy-id POLICY_ID --dataset-id DATASET_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-holdout --holdout-id HOLDOUT_ID
```

Test được lưu riêng ở `data/holdouts/<holdout_id>/`, có observations.csv, selection.json, policy.json, excluded_groups.json, source_dataset_manifest.json và manifest/hash. Nếu có nhiều nhóm hơn cần thiết, phần dư được ghi số lượng; chỉ lấy các mẫu đầu theo thứ tự đã chốt.

Độc lập ở đây được kiểm tra ở mức source/listing_id. Cùng xe đăng lại dưới ID khác có thể chưa được nhận diện. Đây chưa phải đánh giá dự báo thị trường tương lai hoặc bảo đảm đại diện toàn thị trường.

## Đánh giá cấu hình cố định

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml evaluate-holdout --run-id REFIT_RUN_ID --holdout-id HOLDOUT_ID
```

Evaluator kiểm tra hash, cutoff, policy/CV/candidate và không chồng nhóm với dữ liệu fit. Trước tính metric, lưu frozen_policy.json và bản manifest model trước Test. Kết quả ghi ở `experiments/<run_id>/evaluations/independent_test.json`, có fingerprint, metric tổng thể/theo nhóm, độ phủ và model đã chọn.

Lệnh so sánh model đã chọn và baseline đã fit cùng development; không chọn lại model theo Test. Model/params/preprocessing giữ nguyên. Lệnh gọi lại với cùng run/holdout đọc kết quả đã lưu, không tính Test lại; run đã đánh giá bị từ chối nếu đổi holdout. Dữ liệu kết quả bị sửa/mất được phát hiện thay vì âm thầm chấm lại.

`evaluate` dành cho holdout của run train cũ; refit dùng `evaluate-holdout` với Test mới đã đóng băng. Các lệnh verify không fit model hoặc đánh giá Test.

Sau khi đã có kết quả Test, có thể khôi phục dự đoán để đối chiếu đúng metric đã lưu và xuất biểu đồ:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.report_holdout --run-id REFIT_RUN_ID
```

Script lưu CSV dự đoán, metric mô tả theo phân khúc giá thật và PNG trong `diagnostics/`. Đây là phân tích sau đánh giá: không fit, chọn lại model, thay kết quả Test hoặc biến phân khúc giá thật thành feature.

## Kiểm thử

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -p test_ml_refit.py -v
```

Kiểm thử bao gồm known-group exclusion kể cả mẫu bị loại, cutoff/thứ tự chọn, Test chưa đủ mẫu, hash, refit/save-load/predict, poison Test cũ và mới không đổi phần fit, policy khác CV bị từ chối và replay kết quả không chấm lại Test.
