# Thử nghiệm cây quyết định và rừng ngẫu nhiên, giới hạn 100

## Thiết lập

- Dữ liệu `used-cars-v1-d35c47b5b4f3a7ac`, split theo nhóm `group-3a65f6f44dbb8282`.
- Fit 32.564 mẫu Train; so sánh trên 4.496 mẫu Validation theo MAE. Tiền xử lý chỉ fit trên Train.
- Không chấm Test. Validation đã được sử dụng nhiều lần để lựa chọn cấu hình nên điểm có thể lạc quan.
- Giới hạn độ sâu tối đa 100 và số cây rừng tối đa 100. Chỉ có thể kết luận trong số các cấu hình đã thử, không chứng minh tối ưu toàn cục.

## Cây quyết định

Với `min_samples_leaf=2`, `min_impurity_decrease=25`, dùng toàn bộ đặc trưng tại mỗi nút, seed 42: đã tính dự đoán cho mọi độ sâu 1–100. Độ sâu 55 có MAE thấp nhất trong phép quét này: **107,714 triệu đồng**. Cây đầy đủ thực tế sâu 71. Kết quả depth 49 và 60 đã đối chiếu với hai cây fit độc lập; chi tiết tại `tree_depth_1_100_20261213/summary.json`.

Thử riêng depth 49, leaf 2, `min_impurity_decrease=100` đạt **107,436 triệu đồng**, tốt hơn phép quét trên theo MAE. Với depth 49, leaf 3, gain 25, MAE 113,535 triệu; depth 32, leaf 2, gain 25, MAE 113,593 triệu. Những cấu hình này không phải phép quét mọi tổ hợp leaf/gain/depth.

Đã quét bổ sung độ sâu 1–100 với leaf 2 và `min_impurity_decrease=100`: độ sâu **55** cho MAE thấp nhất **107,381 triệu đồng**; cây đầy đủ thực tế sâu 70. Dự đoán depth 49 được đối chiếu với cây fit riêng. Chi tiết tại `tree_gain100_depth_1_100_20261213/summary.json`.

Với leaf 1 và `min_impurity_decrease=0`, độ sâu tốt nhất trong 1–100 là **58**, MAE **109,078 triệu đồng**, cây thực tế sâu 84. Điểm tại depth 49 đã đối chiếu với cây fit riêng; chi tiết tại `tree_leaf1_gain0_depth_1_100_20261213/summary.json`.

## Rừng ngẫu nhiên

Hai cấu hình đã hoàn tất tại cùng 21 cây:

| Độ sâu tối đa | Tỷ lệ đặc trưng | Số cây | MAE Validation (triệu đồng) |
| ---: | ---: | ---: | ---: |
| 32 | 75% | 21 | 96,157 |
| 49 | 50% | 21 | 95,464 |

Cả hai dùng `min_samples_leaf=2`, seed 42. Đã quét số cây từ 1 đến 100 cho cấu hình depth 49, 50% đặc trưng, leaf 2, split 2, gain 0, seed 42. Kết quả một số mốc:

| Số cây | MAE (triệu đồng) | RMSE (triệu đồng) | R² |
| ---: | ---: | ---: | ---: |
| 6 | 103,543 | 736,373 | 0,7187 |
| 21 | 95,464 | 749,652 | 0,7085 |
| 41 | 94,143 | 763,495 | 0,6976 |
| 69 | 93,772 | 762,870 | 0,6981 |
| **74** | **93,770** | **760,803** | **0,6998** |
| 100 | 94,145 | 767,663 | 0,6943 |

Mốc **74 cây** có MAE thấp nhất trong 100 mốc đã thử, nhưng chỉ thấp hơn mốc 69 cây khoảng 2.595 đồng về MAE trung bình; khác biệt này không chứng minh 74 cây tốt hơn trên dữ liệu mới. Tại 6 cây, RMSE và R² tốt hơn các mốc được chọn theo MAE. Tăng số cây không bảo đảm mọi chỉ số đều cải thiện.

Chi tiết `forest_100_20261213/forest_d49_f50_leaf2/summary.json`. Cấu hình rừng khác chỉ được so sánh tới 21 cây; không quét mọi tổ hợp độ sâu, số cây và đặc trưng, nên đây không phải chứng minh tối ưu toàn cục. Cây 1–21 nằm trong checkpoint `forest_21_compare_20261213/forest_d49_f50_leaf2/forest_checkpoint.json`, cây 22–100 được lưu riêng trong `trees/`; đây là artifact thực nghiệm, chưa tạo model run dùng trực tiếp với CLI dự đoán.

Đã tải lại các cây đã chọn và đối chiếu dự đoán từng cây với kết quả đã lưu; tính lại MAE Validation của rừng 74 cây và cây đơn depth 55/gain 100 thành công. Bằng chứng tại `forest_100_20261213/forest_d49_f50_leaf2/verification.json`. Không chấm Test và không chạy bộ test phần mềm.

## So sánh thêm giới hạn độ sâu rừng 49 và 100

Đã huấn luyện thêm rừng có `max_depth=100`, các tham số còn lại giống rừng depth 49, cùng seed 42 và mẫu bootstrap; tính điểm cho từng số cây 1–100. `max_depth=100` là giới hạn, không có nghĩa mọi cây đều có đúng 100 tầng.

| Độ sâu tối đa | Số cây | MAE Validation (triệu đồng) | RMSE (triệu đồng) | R² |
| ---: | ---: | ---: | ---: | ---: |
| 49 | 74 | 93,770 | 760,803 | 0,6998 |
| 100 | 74 | 94,315 | 759,085 | 0,7011 |
| 49 | 98 | 94,156 | 766,753 | 0,6950 |
| 100 | 98 | 93,926 | 757,769 | 0,7021 |
| 49 | 100 | 94,145 | 767,663 | 0,6943 |
| 100 | 100 | 93,942 | 759,001 | 0,7012 |

Trong các mốc của riêng rừng depth 100, 98 cây có MAE thấp nhất. So sánh hai giới hạn ở 98 hoặc 100 cây thì depth 100 thấp hơn về MAE; so sánh hai cấu hình tốt nhất đã tìm theo MAE thì depth 49/74 cây thấp hơn depth 100/98 cây. Kết quả không chứng minh giới hạn độ sâu nào tốt nhất trong 1–100 vì chưa quét các độ sâu rừng trung gian; Validation cũng đã được dùng lặp lại.

Kết quả chi tiết `forest_depth100_20261213/summary.json`. Các cây và ma trận đặc trưng được giữ trên máy, không nằm trong nhánh Git; đây chưa phải run CLI để dự đoán.

Đã tải lại cả 98 cây được chọn, đối chiếu dự đoán từng cây và tái tạo MAE Validation; kết quả lưu ở `forest_depth100_20261213/verification.json`.
