# Thực nghiệm baseline, Linear Regression, Decision Tree và Random Forest

Run: `20261123T135027_24cfd1c2`
Dataset: `used-cars-v1-babcd287eed6c509`

Số mẫu: {'train': 511, 'validation': 109, 'test': 110}
Preprocessing fit trên Train: 130 feature.

| Mô hình | Validation MAE (triệu đồng) | RMSE (triệu đồng) | R² | Số mẫu |
| --- | ---: | ---: | ---: | ---: |
| global_median | 867.376 | 1574.343 | -0.2267 | 109 |
| grouped_median | 732.812 | 1401.328 | 0.0281 | 109 |
| linear_regression | 478.435 | 770.201 | 0.7064 | 109 |
| decision_tree | 519.108 | 956.345 | 0.5473 | 109 |
| random_forest | 415.382 | 739.946 | 0.7290 | 109 |

Chọn tạm thời bằng MAE trên Validation: **random_forest**.
Gradient Descent: 10000 bước; converged=False.

Test chưa được đánh giá trong lệnh train. Đây là kết quả thực nghiệm trên giá rao bán, không phải giá giao dịch.
Sai số theo hãng/model/tuổi xe và số mẫu nằm trong metrics.json; nhóm ít mẫu cần được diễn giải thận trọng.
Giới hạn: nhóm hiện dựa trên source/listing_id; cùng xe đăng lại dưới ID khác vẫn có thể chưa được nhận diện.
Các thử nghiệm này chưa chứng minh khả năng dự đoán trên thị trường hoặc thời điểm khác.

Giảm MAE của mô hình được chọn so với global_median: 451.994 triệu đồng (52.11%).

Giảm MAE của mô hình được chọn so với grouped_median: 317.430 triệu đồng (43.32%).
