# Huấn luyện và dự đoán giá xe bằng NumPy

Sau khi đã có Test lịch sử, đọc [ML_REVIEW.md](ML_REVIEW.md): dựng ledger, xuất dataset development và truyền `--usage-id` cho `train`. Lệnh sẽ chặn nhóm Test trước khi fit; không dùng lại toàn bộ dữ liệu rồi shuffle thành Test mới.

## Môi trường

Chạy từ thư mục repo trong PowerShell:

```powershell
& '.\.venv\Scripts\python.exe' -m pip install -r requirements-ml.txt
& '.\.venv\Scripts\python.exe' -m pip check
```

`requirements-ml.lock.txt` lưu phiên bản đã cài trong môi trường phát triển. Phần ML dùng NumPy tự cài; Matplotlib dùng xuất PNG. Crawler và lệnh chuẩn bị dữ liệu vẫn dùng được với `requirements.txt`.

Để khôi phục đúng các phiên bản dependency của thực nghiệm đầu tiên trong môi trường mới:

```powershell
& '.\.venv\Scripts\python.exe' -m pip install -r requirements-ml.lock.txt
```

Số liệu và artifact đã chạy: [Thực nghiệm đầu tiên](EXPERIMENT_001.md).

Chọn cấu hình trên dữ liệu phát triển bằng [Grouped Cross Validation](ML_CV.md): lệnh `cross-validate` và `verify-cv`, có artifact từng fold và loại Test nguồn khỏi CV.

Sau CV có thể [refit ứng viên đã chọn và đánh giá trên nhóm tin mới](ML_REFIT.md), với chính sách Test chốt trước thu thập và kiểm tra không chồng nhóm.

## Dataset và split

Sau mỗi lượt crawl kết thúc, chạy `prepare-data` rồi đọc `quality.md` theo `docs/ML_DATA.md`. Lệnh trả về `dataset_id`; thay `DATASET_ID` trong các ví dụ bằng ID đó.

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml split --dataset-id DATASET_ID
```

Mặc định chia theo nhóm 70% Train, 15% Validation, 15% Test, seed 42. Tỷ lệ tính theo số nhóm; số dòng có thể khác khi nhóm có nhiều quan sát. Nhóm không xuất hiện ở hai tập, các ID quan sát phủ đúng dataset và được lưu ở `data/splits/group-<hash>.json`. Tập chia được tái lập khi đổi thứ tự đọc dòng.

Bản hiện tại chia theo nhóm `(source, listing_id)`. Nhận diện cùng xe dưới ID khác và bộ chia theo thời gian là phần cần bổ sung khi có bằng chứng/lịch sử đủ rộng. Không diễn giải holdout hiện tại thành kiểm chứng dự báo thị trường tương lai.

## Huấn luyện

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml train --dataset-id DATASET_ID
```

Lệnh mặc định yêu cầu 500 mẫu, chạy năm phương pháp trên cùng Train và so sánh trên cùng Validation:

- `global_median`: trung vị toàn Train.
- `grouped_median`: trung vị theo hãng/model khi có ít nhất 20 mẫu, fallback về hãng đủ 20 mẫu rồi toàn Train.
- `linear_regression`: Batch Gradient Descent bằng NumPy, hồi quy tuyến tính đa biến không Ridge; mặc định learning rate 0.03, tối đa 10.000 bước.
- `ridge_regression`: hồi quy đa biến có Ridge, cùng bộ giải và tham số học, mặc định hệ số phạt 0,01. Thay hệ số dương bằng `--ridge`; không ảnh hưởng model không Ridge.
- `decision_tree`: CART regression, chọn phép chia giảm tổng bình phương sai số tốt nhất; mặc định max_depth=8, min_samples_leaf=2.

Các tham số có thể điều chỉnh bằng Validation: `--learning-rate`, `--max-iterations`, `--ridge`, `--min-category-count`, `--min-group-size`; `--seed` thay cách chia tập. Không thay đổi chúng dựa trên Test. Với dữ liệu nhỏ để thử kỹ thuật, có thể dùng `--allow-small-data`; báo cáo ghi rõ đây là lần chạy dưới 500 mẫu. `--no-plots` bỏ phần xuất biểu đồ.

Hai model tuyến tính có hệ số, trạng thái hội tụ và metric Validation riêng, dùng cùng tiền xử lý. `models/linear/model.py` chứa công thức loss/gradient chung; `models/linear/ordinary/` ràng buộc Ridge bằng 0, `models/linear/ridge/` yêu cầu hệ số dương. Code cũ và artifact lịch sử có thể lưu `linear_regression` với `ridge > 0`; không đổi tên hay suy diễn lại model cũ, kiểm tra `params.ridge` của artifact. Cấu hình CV cũ cũng giữ ý nghĩa cũ.

KNN hồi quy được tự cài bằng NumPy trong `car_price_ml/models/knn/model.py`. Thêm `--include-knn --knn-neighbors 5` vào lệnh train để huấn luyện và so sánh nó cùng các mô hình khác; `n_neighbors` phải không vượt số mẫu Train. Với CV, truyền `--config examples/cv_knn.json` và một `--run-id` nguồn thích hợp. Run được lưu KNN có thể dự đoán bằng `--model knn`; các run cũ không tự có model này. Đây là KNN chính xác với khoảng cách Euclid trên ma trận số sau tiền xử lý và giá dự đoán là trung bình giá k láng giềng, không dùng scikit-learn.

`--knn-weights` chọn `uniform` (mặc định), `distance` (trọng số 1/d) hoặc `distance_squared` (1/d²). Nếu trong k láng giềng có khoảng cách bằng 0 theo phép tính số, chỉ lấy trung bình các láng giềng đó. Cấu hình này cũng dùng được trong CV bằng trường `weights` của ứng viên KNN. Artifact cũ không lưu `weights` được mặc định đọc là `uniform`.

KNN lưu toàn bộ ma trận đặc trưng và nhãn Train, nên bundle JSON có thể lớn; đánh giá trên tập lớn, nhất là tính điểm Train và CV nhiều fold, có thể tốn thời gian. Dự đoán Train có thể chọn chính mẫu làm láng giềng, vì vậy metric Train mang tính lạc quan. Một số đặc trưng được one-hot và chuẩn hóa, nên cách định nghĩa khoảng cách có thể ảnh hưởng mạnh tới chất lượng. Ưu tiên so sánh trên Validation, giữ Test dành riêng.

Tham số cây: `--tree-max-depth`, `--tree-min-samples-leaf`, `--tree-min-samples-split`, `--tree-max-features`, `--tree-min-impurity-decrease`. Cây dùng phép chia `<= threshold`, leaf trả trung bình nhãn; không chia giữa các giá trị feature bằng nhau. Khi hòa sai số, giữ phép chia xuất hiện trước theo thứ tự feature/ngưỡng ổn định. Đây là các điều kiện dừng trước khi chia, chưa có cắt tỉa sau huấn luyện.

`min_impurity_decrease` là mức giảm SSE chia cho số mẫu tại nút, mặc định 0; mức giảm phải đạt ngưỡng mới chia. Vì giá mục tiêu được tính theo triệu đồng, đơn vị ngưỡng là triệu đồng bình phương. Forest có ngưỡng tương ứng `--forest-min-impurity-decrease` áp dụng cho từng cây. Không so trực tiếp ngưỡng này với công thức chuẩn hóa theo toàn bộ tập Train của thư viện khác.

### Rừng ngẫu nhiên (tùy chọn)

`car_price_ml/models/forest/model.py` tự cài bằng NumPy: mỗi cây học từ một mẫu bootstrap của Train và chọn ngẫu nhiên tập đặc trưng ở mỗi nút. Giá dự đoán là trung bình dự đoán của các cây. Thêm `--include-forest` vào lệnh train; mặc định tùy chọn này dùng 20 cây, depth 10, leaf 2 và `sqrt` đặc trưng mỗi nút. Thay bằng `--forest-n-estimators`, `--forest-max-depth`, `--forest-min-samples-leaf`, `--forest-min-samples-split` và `--forest-max-features`.

`--tree-max-features` và `--forest-max-features` nhận `all`, `sqrt`, số nguyên dương hoặc tỷ lệ thực trong (0, 1], ví dụ `0.5`. Dùng `--model random_forest` để dự đoán khi run có lưu rừng. Các run lịch sử lưu forest theo schema 1 được hỗ trợ đọc lại, nhưng chưa được kiểm tra trong lượt khôi phục. Forest có thể chạy lâu và lưu file lớn; chưa có kết quả huấn luyện mới cho phần khôi phục này. Cấu hình CV tham khảo: `examples/cv_trees.json`.

Mô hình được chọn tạm thời bằng MAE nhỏ nhất trên Validation trong các phương pháp đã chọn chạy. Mô hình được chọn có thể là baseline; kết quả đó cần được báo cáo trung thực. Test chưa được đánh giá trong lệnh train.

### Tiền xử lý

- Biến số: `car_age`, `mileage`, `mileage_per_year`, `engine_capacity_l`, `seats`.
- Điền median học từ Train; cột hoàn toàn thiếu dùng 0 và có cờ thiếu riêng. Mỗi biến số có cờ thiếu; giữ riêng kilomet 0 và chưa biết kilomet.
- Standardization theo mean/std trên Train; std bằng 0 dùng scale 1.
- One-hot cho brand, model, trim, fuel, transmission, body_type, origin, location, seller_type và trạng thái dung tích.
- Category có dưới 5 mẫu Train mặc định vào OTHER. Category chưa thấy vào UNKNOWN; giá trị thiếu vào MISSING. Các trường hợp này có cột riêng.
- Giá, biến suy ra từ giá, ID, URL, ảnh và timestamp thô không được dùng làm feature.
- Giá đích của Linear Regression/Tree/Forest/KNN được đổi sang triệu đồng khi fit; dự đoán và metrics được chuyển về VND.

Tất cả median/scaler/vocabulary được fit trên Train, lưu lại và dùng nguyên trạng cho Validation, Test và dự đoán mới. Mỗi lần chạy có `fit_sample_count` để đối chiếu số mẫu Train.

## Artifact

Lệnh in `run_id`. Các file chính:

```text
experiments/<run_id>/
  manifest.json                 # Cấu hình, phiên bản code/dependencies, hash và metrics
  splits.json                   # ID quan sát chính xác của từng tập
  metrics.json                  # Train/Validation, tổng thể và theo nhóm kèm số mẫu
  validation_predictions.csv
  train_eda.json
  train_price_distribution.png
  training_loss.png
  validation_diagnostics.png
  report.md
saved_models/<run_id>/
  bundle.json                   # Các model đã chạy, preprocessing, feature order, đơn vị và phạm vi
```

`experiments/` và `saved_models/` được gitignore; file có trên máy và được điểm neo tham chiếu. Dùng cùng `--output-dir` khi train, evaluate và predict nếu muốn lưu ở thư mục khác. Model/split được kiểm tra hash khi tải; trước khi công bố artifact, lệnh train kiểm tra dự đoán trước/sau save-load.

Biểu đồ dùng backend Agg, không mở cửa sổ. EDA và biểu đồ phân bố giá dùng Train. Biểu đồ actual/predicted và residual dùng Validation. `metrics.json` kèm MAE/RMSE theo triệu đồng, MSE theo VND², R² và số mẫu. R² không xác định khi dưới hai mẫu hoặc nhãn hằng được ghi `null` cùng lý do. Dự đoán âm được tính vào metric và đếm riêng, không âm thầm sửa.

## Đánh giá model đã lưu

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml evaluate --run-id RUN_ID
```

Mặc định chỉ đánh giá Validation, dùng đúng dataset/split/preprocessing đã lưu. Chỉ khi đã chốt cấu hình để đánh giá cuối mới chọn `--partition test`. Lệnh lưu nhật ký đánh giá; đánh giá Test không tự chọn lại mô hình. Việc tiếp tục phát triển theo kết quả Test phải được ghi nhận và cần tập đánh giá độc lập mới cho kết luận sau đó.

## Dự đoán giá rao bán

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id RUN_ID --input examples/predict_car.json
```

Ví dụ input đã có `valuation_time` cố định để tái lập. Có thể ghi đè bằng `--observed-at '2026-11-12T09:00:00+07:00'`. Khi cả hai đều thiếu, dùng thời điểm yêu cầu hiện tại theo UTC+7 để tính tuổi xe. `--model` chọn `global_median`, `grouped_median`, `linear_regression`, `ridge_regression`, `decision_tree`, `random_forest` hoặc `knn` nếu model đó đã lưu trong run; mặc định dùng mô hình đã chọn bằng Validation.

Đầu vào cần xác nhận `condition=used`, số chỗ 4–9 và năm hợp lệ tại thời điểm định giá. Kilomet phải không âm và theo km, hoặc để thiếu. Kết quả là ước lượng giá rao bán bằng VND, có tuổi xe và danh sách feature phân loại chưa thấy khi Train. Không xuất khoảng dự đoán khi chưa hiệu chỉnh thống kê.

## Kiểm tra

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
```

Các kiểm thử hiện có bao gồm metric, gradient, phép chia cây, save/load và chia nhóm; một số kiểm thử được bỏ qua nếu chưa cài NumPy. Thay đổi thêm KNN chưa được kiểm thử trong lượt triển khai này.
