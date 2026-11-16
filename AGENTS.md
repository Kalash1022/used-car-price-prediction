# Hướng dẫn tiếp tục dự án

## Khi bắt đầu triển khai hoặc nhận yêu cầu "tiếp tục"

1. Đọc `docs/PROJECT_STATE.md` và kiểm tra `git status --short`.
2. Đối chiếu file, log và artifact thực tế với điểm neo; không mặc định thao tác đang dở đã hoàn tất.
3. Làm phần việc kế tiếp theo `docs/lo_trinh_xay_dung_mo_hinh_ml_du_doan_gia_xe.md` và yêu cầu mới nhất của người dùng.

## Quyết định đã chốt

- Tập ML đầu tiên: xe đã qua sử dụng, 4–9 chỗ; mục tiêu là giá rao bán.
- Tuổi xe lịch sử tính theo thời điểm quan sát UTC+7, dự đoán mới dùng thời điểm định giá.
- ML cốt lõi tự cài bằng Python và NumPy.
- Người dùng tiếp tục thủ công sau khi hạn mức reset. Cập nhật điểm neo theo từng phần việc, không phụ thuộc việc biết chính xác hạn mức còn lại.
- Đã được phép crawl thêm khi cần: giới hạn 100 URL mỗi lượt, delay ít nhất 2 giây, giữ robots/rate limit/retry và dừng khi nguồn bị chặn.
- Giữ raw và snapshot cũ để truy vết; dataset ML là dữ liệu dẫn xuất có phiên bản riêng.

## Khi kết thúc một phần việc hoặc lượt làm việc

Cập nhật `docs/PROJECT_STATE.md` với phần đã làm, kiểm tra đã chạy và kết quả, lỗi/công việc còn dang dở, dataset/snapshot ID, lệnh tái tạo và bước kế tiếp cụ thể. Ghi rõ các thay đổi chưa được kiểm tra. Chỉ kết luận hoàn thành mốc khi có bằng chứng nghiệm thu.
