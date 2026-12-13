# Thực nghiệm baseline, Linear Regression, Decision Tree và Random Forest

Run: `20261211T154918_44c9e632`
Dataset: `used-cars-v1-d35c47b5b4f3a7ac`

Số mẫu: {'train': 32564, 'validation': 4496, 'test': 2371}
Preprocessing fit trên Train: 359 feature.

| Mô hình | Validation MAE (triệu đồng) | RMSE (triệu đồng) | R² | Số mẫu |
| --- | ---: | ---: | ---: | ---: |
| global_median | 499.723 | 1424.476 | -0.0525 | 4496 |
| grouped_median | 263.319 | 1132.201 | 0.3351 | 4496 |
| linear_regression | 366.403 | 1112.576 | 0.3579 | 4496 |
| decision_tree | 262.266 | 884.941 | 0.5938 | 4496 |
| random_forest | 317.566 | 1074.349 | 0.4013 | 4496 |

Chọn tạm thời bằng MAE trên Validation: **decision_tree**.
Gradient Descent: 500 bước; converged=False.

Test chưa được đánh giá trong lệnh train. Đây là kết quả thực nghiệm trên giá rao bán, không phải giá giao dịch.
Sai số theo hãng/model/tuổi xe và số mẫu nằm trong metrics.json; nhóm ít mẫu cần được diễn giải thận trọng.
Giới hạn: nhóm hiện dựa trên source/listing_id; cùng xe đăng lại dưới ID khác vẫn có thể chưa được nhận diện.
Các thử nghiệm này chưa chứng minh khả năng dự đoán trên thị trường hoặc thời điểm khác.

Giảm MAE của mô hình được chọn so với global_median: 237.456 triệu đồng (47.52%).

Giảm MAE của mô hình được chọn so với grouped_median: 1.053 triệu đồng (0.40%).
