# Tập Test ứng viên đang dành riêng — 12/12/2026

Thư mục: `data/reserved_tests/reserved-seats-20261212-v1/`.

## Trạng thái

- `groups.json`: 6.194 nhóm tin đang dành riêng cho quá trình rà Test, gồm cả tin đã tạm hoãn. Một nhóm là một cặp nguồn và ID tin.
- `test_candidates.csv`: 22 tin được chọn tạm theo quy tắc dưới đây; có giá rao để phục vụ đánh giá sau, chưa chạy dự đoán hoặc chấm điểm.
- `deferred.csv`: 6.172 tin chưa được chọn cùng lý do; một tin có thể có nhiều lý do.
- `changes.csv`: thay đổi trong dữ liệu ứng viên, bao gồm số chỗ được ghi theo tiêu đề và chuẩn hóa thông tin.
- `policy.json`, `manifest.json`: quy tắc, nguồn, số lượng và hash file. Quy tắc có tham khảo kết quả rà trước; không phải chính sách được đóng băng trước thời điểm thu thập.

## Cách chọn tạm

Chỉ chọn tin xe cũ có một khai báo số chỗ trong tiêu đề, nằm trong khoảng 4–9, tiêu đề khớp hãng và dòng; năm trong tiêu đề nếu có phải khớp năm xe. Nếu có số chỗ trong mô tả, các số tìm được phải phù hợp với tiêu đề. Tin có dấu hiệu trùng với dữ liệu đã biết hoặc trùng thuộc tính/ảnh trong nhóm ứng viên được đưa vào danh sách chờ. Các cờ mâu thuẫn năm, số chỗ hoặc giá đã định nghĩa trong chính sách cũng được cách ly. Không dùng giá trị giá rao hay dự đoán mô hình để chọn; có dùng cờ chất lượng liên quan đến giá.

Số chỗ được lưu với `seat_evidence_type=unverified_listing_title_claim`: đây là thông tin do người đăng cung cấp, chưa được xác minh từ hãng hay giấy tờ từng xe. Các quy tắc và dấu hiệu trùng có thể bỏ sót hoặc gắn nhầm. Kilomet xung đột hoặc bằng 0 chưa xác minh được để thiếu theo cách xử lý dùng ở tập phát triển; không fit hay tính lại trung vị từ Test.

## Giới hạn

Đây là tập **ứng viên hồi cứu**, không phải Test tương lai được thu thập sau khi cố định chính sách. Dữ liệu đã trải qua rà soát tổng hợp và sự độc lập của xe đăng lại chưa thể xác nhận. Chỉ có 22 tin và việc chỉ chọn các tin có số chỗ trong tiêu đề có thể tạo sai lệch mẫu; không đủ đại diện cho thị trường. Cần rà thủ công số chỗ, tin đăng lại và lịch sử trước khi xem là tập đánh giá; nên tiếp tục thu thập dữ liệu mới cho Test độc lập.

Cả 6.194 nhóm được ghi vào registry dành riêng và ledger `usage-7bf66f6aea83b7af` với vai trò `test_reserved`. Các đường chạy Train, CV và refit trong dự án có kiểm tra registry. Các script hoặc phần mềm ngoài những đường chạy này có thể không áp dụng kiểm tra, nên vẫn cần giữ các tin này khỏi dữ liệu huấn luyện. Ledger cũ không còn cập nhật sau khi tạo registry; cần dùng ledger mới và tạo lại khi lịch sử thay đổi. Không di chuyển/xóa/sửa file đã đóng băng; thay đổi cần tạo phiên bản mới.

File ứng viên chưa được kết nối với lệnh đánh giá Test của dự án. Trước khi dùng, cần xác minh và chốt dữ liệu, mô hình, chính sách và cách đánh giá; không nhầm file này với holdout tương lai được tạo bởi CLI.
