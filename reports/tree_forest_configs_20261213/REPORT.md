# So sánh cấu hình Decision Tree và Random Forest

Ngày chạy: 13/12/2026. Bộ dữ liệu `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, seed 42: 32.564 Train và 4.496 Validation. Tiền xử lý được fit trên Train; các lượt kiểm tra usage ledger `usage-48747958e9235950` và nhóm Test dự phòng trước fit. Không đánh giá Test.

## Decision Tree

| Cấu hình | MAE (triệu VND) | RMSE (triệu VND) | R² | Nguồn |
| --- | ---: | ---: | ---: | --- |
| Depth 49, leaf 2, gain 25 | **107,723** | 798,477 | 0,6693 | Mốc trước |
| Depth 60, leaf 2, gain 25 | 107,818 | 798,534 | 0,6692 | Lượt này |
| Depth 49, leaf 3, gain 0 | 113,543 | **694,670** | **0,7497** | Lượt này |

Gain là mức giảm SSE chia cho số mẫu tại nút, với giá mục tiêu tính theo triệu VND. Khi chỉ tăng depth từ 49 lên 60, MAE tăng khoảng 0,094 triệu. Cấu hình leaf 3 có MAE lớn hơn nhưng RMSE thấp hơn, phù hợp hơn nếu ưu tiên giảm ảnh hưởng của các sai số rất lớn. Đây là nhận xét trên Validation này, không chứng minh trên dữ liệu mới.

## Random Forest

Các cấu hình dưới đây cùng seed, `min_samples_leaf=2` và 6 cây. Mỗi hàng trong lượt này là kết quả khi đủ 6 cây; các điểm 1–6 được lưu trong `summary.json` của từng cấu hình.

| Depth | Đặc trưng xét ở mỗi nút | MAE (triệu VND) | RMSE (triệu VND) | R² | Nguồn |
| ---: | ---: | ---: | ---: | ---: | --- |
| 32 | 50% | 105,794 | 725,350 | 0,7271 | Mốc trước |
| 32 | 75% | 106,165 | **716,743** | **0,7335** | Lượt này |
| 49 | 50% | **103,543** | 736,373 | 0,7187 | Lượt này |

Ở cùng 6 cây, tăng depth từ 32 lên 49 với 50% đặc trưng giảm MAE khoảng 2,250 triệu (2,13%) nhưng RMSE tăng. Với depth 32, tăng tỷ lệ đặc trưng từ 50% lên 75% làm MAE tăng khoảng 0,372 triệu, trong khi RMSE giảm. Không có cấu hình nào tốt nhất ở mọi chỉ số.

Rừng trước đó có **21 cây**, depth 32 và 50% đặc trưng, đạt MAE 98,708 triệu, RMSE 705,429 triệu và R² 0,7419. Các rừng mới chỉ chạy đến 6 cây: không suy ra kết quả khi tăng chúng lên 21 cây. Rừng 21 cây vẫn là model có MAE thấp nhất trong các cấu hình đã chạy; run `20261212T183349_c9005e15` được giữ nguyên.

## Kết quả và cách tiếp tục

- Thư mục của mỗi cấu hình chứa `summary.json`, `model.json`, `preprocessing.json` và `validation_predictions.csv`; model là payload thực nghiệm, chưa tạo run `predict` mới.
- Rừng có `forest_checkpoint.json` ở mỗi 3 cây; nếu một lượt bị ngắt trước khi hoàn tất, có thể dùng `--resume` cùng `--config` và `--usage-id` hiện hành. Không dùng `--resume` cho lượt đã có `summary.json`.
- Script: `scripts/compare_tree_forest_configs_20261213.py`. Bộ dữ liệu và các model này nằm ở máy local.
- Validation đã được sử dụng nhiều lần để chọn cấu hình, nên các so sánh có thiên lệch lựa chọn. Cần chốt cách chọn model và đánh giá bằng dữ liệu độc lập trước khi kết luận khả năng dự đoán thực tế.
