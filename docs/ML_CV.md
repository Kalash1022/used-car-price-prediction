# Grouped Cross Validation

## Mục đích và phạm vi

CV dùng phần Train+Validation của một run đã lưu để nghiên cứu cấu hình. Tập Test trong split nguồn bị loại khỏi toàn bộ fold, preprocessing, fit và metric CV. Nếu Test nguồn đã được xem, nó vẫn là Test đã xem; CV không tạo ra một Test độc lập mới.

Bước sau CV: [Refit ứng viên và tạo Test từ nhóm mới](ML_REFIT.md).

Với thực nghiệm đầu tiên, có 436 mẫu phát triển và 77 mẫu Test bị loại. Model mặc định và artifact của run nguồn được giữ nguyên. CV lưu model theo từng fold để kiểm tra khôi phục, chưa tự refit một model triển khai trên toàn bộ dữ liệu phát triển.

## Chạy

Từ thư mục repo trong PowerShell, sau khi cài `requirements-ml.lock.txt` hoặc `requirements-ml.txt`:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml cross-validate --run-id 20261111T191159_77defbee
```

Mặc định: 5 fold, seed 42, 9 cấu hình gồm hai baseline, Linear Regression với Ridge 0/0,01, hai cấu hình Tree và ba cấu hình Forest. Grid đầy đủ ở [cv_candidates.json](../examples/cv_candidates.json). Các cấu hình dùng chung kế hoạch fold để so sánh.

Có thể cung cấp grid riêng:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml cross-validate --run-id 20261111T191159_77defbee --folds 5 --seed 42 --config examples/cv_candidates.json
```

`--run-id` neo vào dataset/split đã xác minh hash. `--data-dir` và `--output-dir` phải trỏ đến dữ liệu/run nguồn; CV được lưu trong `experiments/` của cùng output-dir.

## Chia fold và preprocessing

- Nhóm hiện là `(source, listing_id)`. Một nhóm chỉ nằm ở Train hoặc Validation trong từng fold.
- Mỗi mẫu phát triển nằm ở Validation đúng một lần, tạo một dự đoán ngoài fold (OOF) cho mỗi cấu hình.
- Nhóm được xáo trộn bằng seed, sắp theo kích thước giảm dần rồi phân vào fold ít mẫu nhất; không dùng giá hoặc feature để cân bằng.
- Đổi thứ tự dòng đầu vào không làm thay đổi fold. Cần ít nhất số nhóm bằng số fold.
- Mỗi cấu hình/fold fit mới median, cờ thiếu, scaler và vocabulary trên Train của fold. Transform Validation bằng trạng thái đã fit; không học category hoặc giá từ Validation.
- Seed của model ở fold số i (đánh số từ 0) là `(seed + i) % 2**32`.
- Hai baseline và cách tính đơn vị giá giống pipeline huấn luyện thông thường.

Grid JSON yêu cầu `schema_version=1` và mảng `candidates`. Mỗi cấu hình có `name` duy nhất, `model`, `params` tùy chọn và `preprocessing` tùy chọn. Preprocessing hiện chỉ nhận `min_category_count`, mặc định 5. Model seed do CV quản lý nên không đặt `seed` trong params.

```json
{
  "schema_version": 1,
  "candidates": [
    {
      "name": "forest_leaf_3",
      "model": "random_forest",
      "params": {"n_estimators": 100, "max_depth": 8, "min_samples_leaf": 3},
      "preprocessing": {"min_category_count": 5}
    }
  ]
}
```

## Metric và lựa chọn

Chọn cấu hình bằng **MAE gộp trên toàn bộ dự đoán OOF**; khi bằng nhau chọn theo name tăng dần. Mỗi mẫu có trọng số bằng nhau. MAE/RMSE/R² gộp được tính trực tiếp từ các cặp nhãn/dự đoán OOF; không lấy trung bình RMSE hoặc R² từng fold để thay thế metric gộp.

Báo cáo thêm mean/std của metric từng fold, mỗi fold có trọng số bằng nhau; std dùng ddof=0 và không được diễn giải là khoảng tin cậy. Fold ít mẫu hoặc nhãn hằng có R² null như metric thông thường. Dự đoán không dương vẫn được tính nguyên vào metric và đếm riêng.

Kết quả CV phục vụ chọn cấu hình trên dữ liệu phát triển. Sau khi chọn cấu hình, đánh giá phiên bản tiếp cần Test độc lập mới; không lấy kết quả Test cũ để chọn lại model.

## Artifact và kiểm tra khôi phục

Lệnh trả `cv_id`, ví dụ `cv_...`:

```text
experiments/<cv_id>/
  manifest.json                 # Nguồn, cấu hình, seed, phiên bản, hash, thời gian và lựa chọn
  folds.json                    # ID Train/Validation từng fold, ID/nhóm Test bị loại
  candidates.json               # Grid đã điền đủ tham số mặc định
  metrics.json                  # Train/Validation từng fold, OOF gộp và metric theo nhóm
  oof_predictions.csv           # Một dòng/mẫu/cấu hình, có fold và giá gốc VND
  fold_models/fold_00/*.json    # Model cùng preprocessing của mỗi cấu hình/fold
  report.md
```

Metric theo nhóm gồm hãng/model/tuổi xe/khu vực/loại xe, luôn kèm số mẫu. Manifest có hash mọi artifact. File được tạo trong thư mục tạm và chỉ công bố khi hoàn tất tất cả fold và kiểm tra save-load.

Khôi phục từng model và đối chiếu toàn bộ dự đoán OOF đã lưu:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-cv --cv-id CV_ID
```

Lệnh kiểm tra hash dataset/artifact, loại nhóm Test, tính toàn vẹn fold và số mẫu fit preprocessing; không fit lại model hoặc đánh giá Test. Rerun CV tạo ID mới; với cùng dữ liệu/config/seed/code, fold, model và dự đoán/metric tái lập được. Thời gian chạy và timestamp có thể khác.

## Kiểm thử

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -p test_ml_cv.py -v
```

Kiểm thử bao gồm: nhóm nhiều quan sát, thứ tự dòng, kích thước fold khác nhau, metric gộp, save-load, hash bị sửa, CLI/config và hai phép thử leakage: thay đổi toàn bộ dữ liệu Test nguồn không làm thay đổi CV; thay đổi Validation của một fold không làm thay đổi model/preprocessing fit ở fold đó.
