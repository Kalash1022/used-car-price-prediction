# Kết quả tối ưu mô hình — 13/12/2026

## Dữ liệu và cách so sánh

- Mục tiêu: giá rao bán ô tô đã qua sử dụng, 4–9 chỗ.
- Dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`: 32.564 Train và 4.496 Validation.
- Các lượt fit kiểm tra ledger, nhóm Test dự phòng và khôi phục tiền xử lý chỉ fit trên Train. Không chấm Test trong đợt này.
- Validation đã được dùng nhiều lần để chọn tham số; kết quả dưới đây không phải đánh giá độc lập.

## So sánh trên cùng Validation

| Mô hình | Cấu hình | MAE (triệu đồng) | RMSE (triệu đồng) | R² |
| --- | --- | ---: | ---: | ---: |
| Linear log giá | Không Ridge, đạt ngưỡng gradient | 154,283 | 1.034,590 | 0,4448 |
| Ridge log giá | Ridge 0,00001, đạt ngưỡng gradient | 154,354 | 1.034,655 | 0,4447 |
| Decision Tree | Depth 49, leaf 2, gain tối thiểu 25 | 107,723 | 798,477 | 0,6693 |
| KNN | k=5, trọng số 1/khoảng cách | 110,120 | 706,055 | 0,7414 |
| Random Forest | 21 cây, depth 32, leaf 2, 50% đặc trưng/nút | 98,708 | 705,429 | 0,7419 |

Linear/Ridge ở bảng dùng mục tiêu `log(giá VND / 1.000.000)`, sau đó lấy hàm mũ để đổi lại giá VND. Đây là model thử trong `reports/log_linear_converged_20261213/`, chưa được nối vào lệnh predict thông thường. Nó khác thí nghiệm Linear/Ridge trên giá gốc; hội tụ theo objective log không có nghĩa MAE trên giá gốc đã tối ưu.

## Phạm vi thử và tiêu chí dừng

- **Linear/Ridge log:** hệ số Ridge 0; 0,00001; 0,0001; 0,001; 0,01 cho MAE lần lượt 154,283; 154,354; 155,586; 170,581; 225,365 triệu đồng. Tất cả đạt chuẩn gradient L2 thực trên toàn Train ≤ 10⁻⁶. Dùng biểu diễn phổ để tính các mốc tương đương Batch Gradient Descent, không thực thi từng bước: mức không Ridge đạt tại mốc 1.048.576 cập nhật tương đương, chuẩn gradient khoảng 9,04×10⁻⁷. Đây là mốc được kiểm tra, không khẳng định là bước đầu tiên thỏa điều kiện.
- **Decision Tree:** đối chiếu depth 49 với leaf 1/gain 0: 109,709 triệu; leaf 2/gain 0 lịch sử: 107,794 triệu; leaf 2/gain 25: 107,723 triệu; leaf 5/gain 0: 109,155 triệu. Gain là mức giảm SSE chia số mẫu của nút, với giá tính bằng triệu đồng. Cây không có ngưỡng gradient để gọi là hội tụ. Các độ sâu đã thử trước đây có ở `reports/tree_depth_step1_46_60_20261212/`.
- **KNN:** thử k=1–20 và trọng số 1/d, 1/d²; 1/d k=5 đạt MAE 110,120 triệu, k=6 đạt 110,121 triệu. KNN đều k=2 trước đó đạt 118,369 triệu. Với khoảng cách tính được bằng 0, KNN trọng số lấy trung bình các láng giềng khoảng cách 0. Đây là kết quả tốt nhất trong phạm vi đã thử, không chứng minh tối ưu toàn cục.
- **Forest:** `sqrt` đặc trưng/nút với 3/5/10/20 cây đạt MAE 207,275/197,917/199,437/202,533 triệu; dùng 25% đặc trưng và 10 cây đạt 111,779 triệu. Với 50% đặc trưng, từ 19/20/21 cây đạt 98,794/99,170/98,708 triệu. Dừng ở 21 cây do MAE thay đổi tuyệt đối dưới 0,5% trong ba lần thêm cây liên tiếp; đây là quy tắc dừng thực nghiệm, không phải chứng minh hội tụ toán học hay khả năng tổng quát hóa.

## Chạy dự đoán

Tại PowerShell, từ `D:\ML\car-crawler`:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261212T183349_c9005e15 --model random_forest --input examples/predict_car.json
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261212T182027_70d68c46 --model knn --input examples/predict_car.json
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261212T184043_0a2edaa4 --model decision_tree --input examples/predict_car.json
```

Ba model được lưu cục bộ trong `saved_models/<run_id>/`; đã được nạp lại đánh giá Validation, kết quả khớp. Các run này không kèm theo repo Git hoặc notebook Colab hiện tại. Với Fortuner trong file JSON, forest dự đoán 625.856.349 VND, KNN 660.992.390 VND và cây đơn 690.000.000 VND; đây là ví dụ giá rao ước tính, không phải xác nhận giá giao dịch.

## Lưu ý tiếp theo

Đánh giá model đã chốt trên dữ liệu độc lập khi đủ điều kiện, xem kỹ chất lượng tin đắt và tin trùng trước khi sử dụng thực tế. Kết quả Forest và KNN có RMSE lớn hơn MAE nhiều, cho thấy một số sai số lớn. Mọi kết luận hiện tại phụ thuộc vào tập Validation đã được xem nhiều lần.
