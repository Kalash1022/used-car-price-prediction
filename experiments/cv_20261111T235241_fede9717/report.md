# Grouped Cross Validation

CV: `cv_20261111T235241_fede9717`
Source run: `20261111T191159_77defbee`; dataset: `used-cars-v1-12e09571ff2a2684`

Development: 436 mẫu; 5 fold; seed 42.
Loại 77 mẫu Test nguồn khỏi mọi fold. CV không đánh giá Test.

| Cấu hình | OOF MAE (triệu VND) | OOF RMSE (triệu VND) | OOF R² | MAE fold mean ± std (triệu VND) |
| --- | ---: | ---: | ---: | ---: |
| tree_depth_8_leaf_2 | 413.036 | 890.365 | 0.6611 | 412.849 ± 112.530 |
| tree_depth_6_leaf_5 | 465.710 | 913.218 | 0.6435 | 465.555 ± 96.927 |
| forest_depth_10_leaf_1 | 496.544 | 902.005 | 0.6522 | 496.267 ± 95.367 |
| forest_depth_10_leaf_2 | 520.247 | 942.302 | 0.6204 | 519.964 ± 88.921 |
| forest_depth_6_leaf_3 | 606.022 | 1029.634 | 0.5468 | 605.762 ± 89.688 |
| linear_ridge_0p01 | 625.734 | 1023.468 | 0.5522 | 625.564 ± 54.938 |
| linear_ridge_0 | 626.300 | 1023.051 | 0.5526 | 626.048 ± 60.175 |
| grouped_median | 785.190 | 1554.956 | -0.0337 | 785.015 ± 149.663 |
| global_median | 851.011 | 1640.656 | -0.1508 | 850.853 ± 156.616 |

Cấu hình được chọn trên dữ liệu phát triển: **tree_depth_8_leaf_2**.

Pooled OOF tính trên mỗi mẫu đúng một lần; RMSE/R² được tính lại trên toàn bộ dự đoán OOF, không lấy trung bình metric fold.
Mean/std fold dùng trọng số bằng nhau và std quần thể (ddof=0); đây không phải khoảng tin cậy.
Mỗi fold fit mới median/scaler/vocabulary và model trên phần Train của fold; lưu artifact và kiểm tra save-load.
Kết quả dùng chọn cấu hình trên dữ liệu phát triển; cần Test độc lập mới để đánh giá phiên bản tiếp theo.
Lệnh CV không thay model mặc định của run nguồn và không refit model triển khai.
Nhóm hiện dựa trên source/listing_id; chưa nhận diện cùng xe dưới ID khác hoặc đánh giá theo thời gian.
