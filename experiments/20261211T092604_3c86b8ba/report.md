# Thực nghiệm baseline, Linear Regression, Decision Tree và Random Forest

Run: `20261211T092604_3c86b8ba`
Dataset: `used-cars-v1-dec485021d010071`

Số mẫu: {'train': 33762, 'validation': 7233, 'test': 6970}
Preprocessing fit trên Train: 378 feature.

| Mô hình | Validation MAE (triệu đồng) | RMSE (triệu đồng) | R² | Số mẫu |
| --- | ---: | ---: | ---: | ---: |
| global_median | 515.520 | 1366.114 | -0.0572 | 7233 |
| grouped_median | 285.105 | 1061.002 | 0.3623 | 7233 |
| linear_regression | 384.590 | 1025.866 | 0.4038 | 7233 |
| decision_tree | 266.394 | 777.004 | 0.6580 | 7233 |
| random_forest | 345.923 | 1023.553 | 0.4065 | 7233 |

Chọn tạm thời bằng MAE trên Validation: **decision_tree**.
Gradient Descent: 500 bước; converged=False.

Test chưa được đánh giá trong lệnh train. Đây là kết quả thực nghiệm trên giá rao bán, không phải giá giao dịch.
Sai số theo hãng/model/tuổi xe và số mẫu nằm trong metrics.json; nhóm ít mẫu cần được diễn giải thận trọng.
Giới hạn: nhóm hiện dựa trên source/listing_id; cùng xe đăng lại dưới ID khác vẫn có thể chưa được nhận diện.
Các thử nghiệm này chưa chứng minh khả năng dự đoán trên thị trường hoặc thời điểm khác.

Giảm MAE của mô hình được chọn so với global_median: 249.126 triệu đồng (48.33%).

Giảm MAE của mô hình được chọn so với grouped_median: 18.711 triệu đồng (6.56%).
