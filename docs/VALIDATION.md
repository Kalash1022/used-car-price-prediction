# Kiểm tra bản crawler đơn luồng

Ngày kiểm tra: 2026-10-08. Python 3.11.9, Windows 64-bit.

## Kiểm thử tự động

`python -m unittest discover -s tests -v`: 26 test thành công sau bản sửa quá tải.
`python -m pip check`: không có xung đột phụ thuộc.

Đã kiểm tra parser hai nguồn với fixture tổng hợp; chuẩn hóa giá/kilomet tiếng
Việt; lỗi từng item; timeout và HTTP 429/503; Retry-After; rate limit theo host;
robots và redirect; giới hạn response/depth/URL; transaction rollback;
resume sau khi mở lại SQLite; chống trùng; CSV UTF-8 và lịch sử snapshot;
khóa một tiến trình ghi; không đưa ngoại tệ hoặc đơn vị mile vào dataset VND/km.

## Chạy thử nguồn thật

Lệnh: `python -m car_crawler crawl --source all --max-pages 3 --retries 1 --data-dir data/smoke`.

| Nguồn | Snapshot | URL hoàn tất | Tin hợp lệ | Tin bị loại | URL lỗi |
| --- | --- | --- | --- | --- | --- |
| Bonbanh | 20261008_093839_709005_cb3781 | 3 | 2 | 0 | 0 |
| Chợ Tốt | 20261008_093842_849361_470875 | 3 | 2 | 0 | 0 |

Mỗi nguồn dừng do đạt giới hạn; hàng đợi còn được lưu để resume.
robots.txt và các trang trả HTTP 200. Đã kiểm tra các trường ID, hãng, model,
năm, giá, kilomet và địa điểm trong CSV. File tổng hợp có 4 dòng dữ liệu:
`data/smoke/processed/cars_clean.csv`.

Tiếp tục một snapshot mẫu:

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --resume 20261008_093839_709005_cb3781 --max-pages 10 --data-dir data/smoke
```

Đây là kiểm tra nhỏ để xác minh luồng; chưa đánh giá độ bao phủ hoặc độ chính
xác trên toàn bộ tin của từng nguồn. Một số trường tùy chọn có thể trống nếu
nguồn không cung cấp. Giá rao có thể khác giá giao dịch hoặc là giá trả trước;
dataset vẫn cần được rà soát trước khi dùng cho bài toán dự đoán giá.

Concurrency, lịch tự động và training ML chưa được triển khai trong bản này.

## Sửa trường hợp Bonbanh trả HTTP 200 nhưng máy chủ quá tải

Response 693 byte của snapshot `20261008_101048_569446_76ae47` chứa thông báo
máy chủ quá tải và meta refresh 30 giây. Đã thêm hook `retry_response` cho
adapter nguồn để nhận diện lỗi tạm thời trong nội dung HTTP 200. Downloader
đợi ít nhất 30 giây rồi retry trong cùng ngân sách với lỗi HTTP/mạng; nếu hết
retry, engine giữ response cuối và queue, kết thúc `unavailable`.
Queue hết nhưng vẫn có URL failed được báo `completed_with_errors`.

Đã kiểm thử quá tải rồi phục hồi, quá tải kéo dài với ngân sách retry chung,
lưu raw/queue và resume, cùng nhận diện trạng thái kết thúc có lỗi.
Chạy thật giới hạn 2 URL với delay 3 giây tại `data/overload_check`:
snapshot `20261008_101416_753731_7904bf` tải được trang danh sách và một trang
chi tiết, lưu 1 tin hợp lệ, không có URL failed. Ở lượt này máy chủ trả trang
bình thường, nên nhánh retry quá tải được xác minh bằng kiểm thử mô phỏng.
