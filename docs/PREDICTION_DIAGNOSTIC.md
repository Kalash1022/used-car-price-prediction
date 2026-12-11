# Chẩn đoán dự đoán không đổi theo năm/kilomet — 2026-11-16

## Trường hợp được báo

Input người dùng đang thử là Toyota Fortuner, trim 2.4G 4x2 AT, diesel, SUV, 2.4L, 7 chỗ; năm 2018, 12000 km, định giá tại 2026-11-16 UTC+7. File `examples/predict_car.json` là thay đổi của người dùng sau lần push; giữ nguyên file này.

Run đang dùng: `refit_20261112T014726_ec981a7e`, model `decision_tree`, max_depth=8. Đã đọc model/preprocessing đã lưu, chuyển đổi input bằng `prediction_record` và `Preprocessor.transform`, đi theo các điều kiện của cây; không fit hoặc chấm Test.

## Kết quả tái hiện

Giữ các trường khác như input trên:

| Năm | Kilomet | Tuổi tại định giá | Giá rao bán dự đoán (VND) |
| --- | ---: | ---: | ---: |
| 2010 | 12000 / 150000 / 300000 | 16 | 291604651 |
| 2015 | 12000 / 150000 / 300000 | 11 | 291604651 |
| 2018 | 12000 / 150000 / 300000 | 8 | 623113636 |
| 2019 | 12000 / 150000 / 300000 | 7 | 623113636 |
| 2021 | 12000 / 150000 / 300000 | 5 | 1173756098 |
| 2025 | 12000 / 150000 / 300000 | 1 | 1173756098 |

Đầu vào chuẩn hóa gốc có car_age=8, mileage=12000, mileage_per_year=1500. Ma trận feature thay đổi theo các biến thể, nên không phải input bị bỏ qua hoặc kết quả cache.

## Nguyên nhân trực tiếp

Đường đi gốc `LLLLLRLR` có các điều kiện: dung tích <=2.85L; không phải các hãng Mercedes Benz/Lexus/BMW/Land Rover; tuổi >5.5 và <=9.5; dung tích >1.8L. Không có điều kiện kilomet hoặc kilomet/năm trên đường đi này.

Lá ở độ sâu 8 chứa 44 mẫu development, nhiều hãng/model khác nhau, trung bình giá 623113636 VND sau làm tròn. Cây CART hiện trả trung bình cố định ở lá; các input vào cùng lá có cùng dự đoán. Fit chỉ có 8 mẫu Toyota Fortuner trong tổng 436 mẫu; đây là giới hạn độ chi tiết của model đang chọn, không phải bằng chứng kilomet không tác động đến giá thị trường.

## Hướng xử lý mô hình

- Bổ sung độ phủ theo hãng/model/năm/km và rà soát kilomet đang gắn cờ trước khi fit tiếp.
- So sánh cấu hình cây/rừng và hồi quy tự cài bằng grouped CV trên development đã kiểm soát nhóm; kiểm tra thêm các biến thể input để thấy phản ứng theo tuổi/km.
- Cây/rừng vẫn có thể giữ giá trên một khoảng; hồi quy tuyến tính có dạng liên tục nhưng hệ số/phản ứng thực tế cần kiểm tra từ dữ liệu và không tự bảo đảm giá giảm theo tuổi/km.
- Không chỉnh giá bằng hệ số khấu hao tự đặt hoặc sửa model đã đóng băng chỉ để mọi thay đổi input đều tạo giá khác. Cần đánh giá mô hình thay thế theo quy trình dữ liệu phát triển, giữ kết quả Test lịch sử.

Chưa thay thuật toán, huấn luyện model mới hoặc chạy unit suite trong phần chẩn đoán. Hai tập Test lịch sử đã được xem; không dùng lại để chọn cấu hình mới. Trước CV mới cần xử lý cặp Lexus còn mở theo PROJECT_STATE.
