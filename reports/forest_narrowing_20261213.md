# Rà soát vùng tham số Random Forest

Ảnh chụp lúc khoảng 22:19 ngày 13/12/2026 UTC+7. Bộ dữ liệu `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`; Train 32.564 mẫu, Validation 4.496 mẫu. Cùng seed 42, `max_features=0.5`, `min_samples_leaf=2`, `min_samples_split=2`, `min_impurity_decrease=0`.

Đã có kết quả ở 45/100 độ sâu: 57–100 và 49, mỗi độ sâu 1–100 cây. Đang chạy độ sâu 56. Các độ sâu 1–48 và 50–56 chưa hoàn tất ở thời điểm chụp.

| Độ sâu tối đa | Số cây tốt nhất tại độ sâu | MAE Validation (triệu đồng) |
| ---: | ---: | ---: |
| 49 | 74 | 93,769840 |
| 57 | 87 | 94,387148 |
| 58 | 98 | 94,397486 |
| 59 | 90 | 94,925705 |
| 60 | 51 | **93,414337** |
| 61 | 61 | 95,265676 |
| 62 | 51 | 93,727306 |
| 63 | 51 | 94,419746 |
| 64 | 100 | 95,164242 |
| 65 | 100 | 94,390548 |
| 80 | 98 | 93,960054 |
| 100 | 98 | 93,925777 |

## Vùng ưu tiên

- Ưu tiên **độ sâu 49–65, bước 1**. Trong vùng này độ sâu 50–56 chưa hoàn tất; các mức 49 và 57–65 đã có kết quả. Đây là vùng nối cấu hình 49/74 với các cấu hình 60/51 và 62/51, chưa chứng minh độ sâu dưới 49 kém hơn.
- Ở mỗi độ sâu giữ cả **1–100 cây**: kết quả hiện có sử dụng các tiền tố của cùng rừng, nên khi đã fit 100 cây thì có sẵn điểm cho mọi số cây. Giới hạn tối đa 60 cây sẽ giảm thời gian fit trong các lượt mới, nhưng bỏ qua nhiều cấu hình, trong đó có 49/74; đánh đổi này cần được ghi rõ nếu chọn.
- Thời gian 7 depth còn lại có thể khoảng 5,5–7 giờ dựa trên 47,5–55,5 phút/depth ở 59 và 58; đây chỉ là ước tính, phụ thuộc tải máy và có thể sai đáng kể.

Kết quả là lựa chọn trên cùng một tập Validation đã tái sử dụng nhiều lần. MAE giữa các mức sâu không giảm đều và các cấu hình 49–65 vẫn có thể bỏ sót kết quả tốt hơn ở nơi khác. Không tuyên bố tối ưu trong toàn bộ độ sâu 1–100. Bước tiếp theo sau chọn cấu hình là kiểm tra khả năng tổng quát bằng tập Test phù hợp; không dùng Test để chỉnh tham số.

## Rà soát bổ sung lúc 22:29

- Trên 4.500 cấu hình đã có, depth 60 / 51 cây MAE 93,414337 triệu; depth 60 / 49 cây 93,414535 triệu, chênh khoảng 198 đồng. Độ chênh này rất nhỏ so với mức sai số và không đủ để kết luận cấu hình nào tổng quát tốt hơn.
- Hai cấu hình cạnh tranh khác là depth 62 / 51 cây, MAE 93,727306 triệu, và depth 49 / 74 cây, MAE 93,769840 triệu. Ở các depth 57–59, số cây tốt nhất nằm trong khoảng 87–98; vì vậy chưa có căn cứ loại mọi cấu hình trên 80 cây.
- Người dùng chọn lượt ngắn **depth 56–62**, cộng thêm đối chứng 49/74 đã chạy. Depth 57–62 đã hoàn tất, depth 56 đang chạy. Controller đã được cấu hình dừng sweep sau khi depth 56 hoàn tất; độ sâu 50–55 trong vùng đã chọn trước đó sẽ chưa được thử. Kết quả chỉ là tốt nhất trong những cấu hình đã có. Cơ chế dừng chưa thực thi tại thời điểm ghi.

## Rà soát các cây đã chạy của depth 56 lúc 22:41

Đối chiếu snapshot, kiểm tra hash và provenance dữ liệu/split/mã nguồn, chỉ đọc các mẫu Validation không thuộc nhóm được bảo vệ, rồi tính lại các tiền tố 1–52 cây đã hoàn tất tại depth 56. Ba cây nguồn được dùng lại (18, 25, 52) vì độ sâu thực tế của chúng chưa chạm mức 56.

| Cấu hình | MAE Validation (triệu đồng) | Phạm vi |
| --- | ---: | --- |
| depth 60 / 51 cây | 93,414337 | đã hoàn tất |
| depth 60 / 49 cây | 93,414535 | đã hoàn tất |
| depth 62 / 51 cây | 93,727306 | đã hoàn tất |
| depth 56 / 31 cây | 95,592967 | tạm tốt nhất trong 1–52 cây của depth 56 |
| depth 56 / 52 cây | 95,972517 | tiền tố mới nhất tại thời điểm đọc |

Những kết quả này cho phép tập trung theo dõi cấu hình 60 với khoảng 49–51 cây, nhưng không đủ chứng cứ để loại depth 56 hoặc số cây 53–100: chưa có điểm cho các cấu hình đó. Việc chọn tham số dùng lại cùng Validation và cần đánh giá bằng tập Test phù hợp sau khi chọn, không dùng Test để tiếp tục tinh chỉnh.

## Kết quả sau khi hoàn thành depth 56

Đến 23:17 ngày 13/12, đã có đủ 700 tổ hợp trong vùng depth 56–62, số cây 1–100. Depth 56 tốt nhất ở 87 cây, MAE 95,450311 triệu đồng. Trong vùng này và trong các cấu hình đã chạy, depth 60 / 51 cây có MAE Validation thấp nhất: **93,414337 triệu đồng**, RMSE 751,158654 triệu, R² 0,707321. Đây là kết quả Validation đã tái sử dụng, chưa phải đánh giá độc lập; depth 50–55 và 1–48 chưa được thử đầy đủ.

Controller tự dừng đã gặp `Access denied` khi dùng `taskkill`, nên depth 55 chạy thêm một phần. Đã xác minh danh tính cây tiến trình và dừng thủ công bằng PowerShell; kết quả depth 56 đã được lưu và report đã cập nhật `complete_narrowed`. Kết quả partial của depth 55 chưa được coi là độ sâu hoàn tất.
