# Rà soát dữ liệu D:\DATA — 2026-12-12

## Mục tiêu và phạm vi

Tìm dữ liệu có thể xem xét làm tập đánh giá mới, không huấn luyện hoặc chấm mô hình. Nguồn `D:\DATA` được đọc, không sửa. Cuộc rà soát đối chiếu chính xác cặp `(source, listing_id)` với ledger `usage-2c892337d07702bd`, gồm 49.017 danh tính có nguồn và ID.

Đã đọc `observations.csv` của 12 dataset có manifest trong `D:\DATA\data\datasets`, 17 CSV trong thư mục gốc `data\processed` có trường nguồn và ID, và `data\raw\all_sources.csv`. Hash 12 file observations khớp manifest. Không quét nội dung response thô, inputs lưu trữ, bảng EDA hay mọi đường dẫn khác ngoài phạm vi này. Các file nguồn có thể thay đổi sau lần rà soát.

## Kết quả

- Dataset `used-cars-v1-cefc90b244c173b6` có 48.664 tin; toàn bộ có danh tính trong ledger. Nó đã là nguồn của dữ liệu phát triển và tập Test cũ, không thể xem toàn bộ như tập Test chưa từng dùng.
- Dataset `used-cars-v1-7162f99c40f68a4c` có 48.690 tin, gồm 25 danh tính chưa thấy trong ledger. Gộp tất cả 12 dataset, cũng chỉ có 25 danh tính chưa thấy trong ledger. Cả 25 xuất hiện trong `excluded.csv` của dataset `cefc90...` với cả hai lý do `invalid_record` và `price_needs_review`; cần kiểm tra dữ liệu gốc, không đưa ngay vào tập đánh giá.
- `raw/all_sources.csv` có 64.501 danh tính, 49.017 có trong ledger và 15.484 chưa thấy trong ledger. Cả 15.484 đều có trong `excluded.csv` của dataset `cefc90...`, nghĩa là việc không có trong ledger không chứng minh là dữ liệu chưa từng được xem hoặc đủ tiêu chuẩn. Đối chiếu thêm tất cả `observations.csv` và `excluded.csv` trong `data/ml` của dự án không thấy 15.484 danh tính đó trong các file này theo đúng nguồn/ID. Ledger bỏ qua dòng excluded thiếu `group_id`, nên việc kiểm tra trực tiếp file excluded nguồn là cần thiết.
- Trong 15.484 tin này, **6.194** chỉ có một lý do loại là `seats_unknown`. Đây là nguồn ứng viên để rà soát, không phải 6.194 mẫu Test hợp lệ. Cần xác định đúng số chỗ theo đời và phiên bản, kiểm tra chất lượng, lịch sử đã xem và xe đăng lại trước khi lựa chọn.
- Các tổ hợp lý do còn lại và thống kê từng file trong `summary.json` và `exclusion_review_v2.json`. Mỗi tin có thể có nhiều lý do; không cộng số lượng theo từng lý do đơn lẻ.

## Giới hạn và bước tiếp theo

So khớp theo ID không tìm được toàn bộ xe đăng lại bằng ID khác hoặc trên nguồn khác. Các báo cáo EDA của nguồn và hoạt động ngoài repo cũng có thể đã làm lộ thông tin về dữ liệu; chưa kiểm tra được toàn bộ lịch sử đó. Vì vậy **chưa xác nhận được tập Test độc lập** từ kết quả trên.

Có thể bắt đầu rà 6.194 tin thiếu số chỗ: trước tiên cố định mô hình và quy tắc chọn tập, truy nguồn số chỗ có căn cứ theo cấu hình xe, đối chiếu tin/xe đã dùng, rà lại điều kiện và chất lượng, sau đó đánh giá khả năng dùng mẫu. Mẫu được bổ sung số chỗ dựa trên nguồn lịch sử có thể có sai lệch và không đại diện cho thị trường; báo cáo rõ phương pháp, mức bao phủ và bất định.

Kiểm tra ledger cho toàn dataset phát triển `used-cars-v1-d35c47b5b4f3a7ac` trả `allowed=false`: 2.371 group đang được đánh dấu Test trong dataset, không được dùng toàn bộ dataset để phát triển. Các thí nghiệm trước đã kiểm tra riêng Train/Validation không giao các group được bảo vệ. Cuộc rà soát này không chấm Test hay fit model.

Tái lập từ `D:\ML\car-crawler` bằng `python -m scripts.audit_data_available_20261212` và `python -m scripts.audit_data_available_excluded_20261212` sau khi chỉ định thư mục đầu ra mới; script mặc định từ chối ghi đè các artifact đã tồn tại.
