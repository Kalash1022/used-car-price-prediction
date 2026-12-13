# Thực nghiệm baseline, Linear Regression, Decision Tree và Random Forest

Run: `20261111T191159_77defbee`
Dataset: `used-cars-v1-12e09571ff2a2684`

Số mẫu: {'train': 359, 'validation': 77, 'test': 77}
Preprocessing fit trên Train: 101 feature.

| Mô hình | Validation MAE (triệu đồng) | RMSE (triệu đồng) | R² | Số mẫu |
| --- | ---: | ---: | ---: | ---: |
| global_median | 726.662 | 1414.645 | -0.1386 | 77 |
| grouped_median | 696.403 | 1388.958 | -0.0976 | 77 |
| linear_regression | 531.395 | 747.927 | 0.6817 | 77 |
| decision_tree | 420.184 | 774.107 | 0.6591 | 77 |
| random_forest | 418.790 | 676.112 | 0.7399 | 77 |

Chọn tạm thời bằng MAE trên Validation: **random_forest**.
Gradient Descent: 10000 bước; converged=False.

Test chưa được đánh giá trong lệnh train. Đây là kết quả thực nghiệm trên giá rao bán, không phải giá giao dịch.
Sai số theo hãng/model/tuổi xe và số mẫu nằm trong metrics.json; nhóm ít mẫu cần được diễn giải thận trọng.
Giới hạn: nhóm hiện dựa trên source/listing_id; cùng xe đăng lại dưới ID khác vẫn có thể chưa được nhận diện.
Các thử nghiệm này chưa chứng minh khả năng dự đoán trên thị trường hoặc thời điểm khác.

Giảm MAE của mô hình được chọn so với global_median: 307.872 triệu đồng (42.37%).

Giảm MAE của mô hình được chọn so với grouped_median: 277.612 triệu đồng (39.86%).
