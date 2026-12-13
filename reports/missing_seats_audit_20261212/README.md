# Rà soát 6.194 tin thiếu số chỗ

## Phạm vi và cách làm

Chọn 6.194 tin từ `excluded.csv` của `used-cars-v1-cefc90b244c173b6` chỉ có lý do `seats_unknown`, có cặp nguồn/ID chưa có trong ledger `usage-2c892337d07702bd`. Đã xác nhận hash file nguồn theo manifest, đủ 6.194 ID riêng biệt và tìm đủ các ID trong `raw/all_sources.csv` có hash khớp lần rà trước. Không dùng trường giá để chọn tin, không huấn luyện hay chấm mô hình. Tiêu đề hoặc trang nguồn vẫn có thể nhắc giá; liên kết trang có thể thay đổi và chứa thông tin cá nhân.

## Độ đầy đủ

| Mục | Số tin |
| --- | ---: |
| Tổng số | 6.194 |
| Chợ Tốt / Oto / Bonbanh | 5.655 / 538 / 1 |
| Có hãng, dòng, năm dưới dạng không rỗng | 6.193 |
| Có đủ hãng, dòng, năm và trường `trim` không rỗng | 156 |
| Trường `trim` rỗng | 6.038 |
| Xuất xứ rỗng hoặc `đang cập nhật` | 4.224 |

Có trường không rỗng không chứng minh thông số chính xác. Trường `trim` trống không có nghĩa là tiêu đề hoặc mô tả hoàn toàn không nhắc phiên bản. Nhóm theo hãng/dòng/năm/trim trong `configuration_counts.csv` để ưu tiên rà theo nguồn gốc, không tự suy số chỗ từ tên dòng xe.

## Dấu hiệu cần rà

- 2.299 tin có cùng bộ hãng, dòng, năm, kilomet, nhiên liệu và hộp số với ít nhất một tin lịch sử đã được lập chỉ mục; 989 khớp một tin, 1.034 khớp 2–5 tin và 276 khớp trên 5 tin. Bộ so khớp thiếu số chỗ và người đăng, nên rất dễ trùng ngẫu nhiên. Không tự động kết luận là cùng xe. Không thấy URL ảnh chính giống giữa các tin được so khớp; chưa so sánh nội dung ảnh hoặc các ảnh khác.
- 42 tiêu đề có số kèm từ chỉ chỗ/ghế theo mẫu chữ số và từ khóa đơn giản. Có 37 tin nhắc số từ 4 đến 9 và 5 tin nhắc số ngoài khoảng; đây chỉ là gợi ý, cần xem ngữ cảnh.
- 62 mô tả gốc có mẫu chữ số kèm từ chỉ chỗ/ghế: 23 mô tả nhắc số 4–9, 42 nhắc số ngoài khoảng, 7 có nhiều số khác nhau; các nhóm có thể giao nhau. Một tin có tập số trong tiêu đề khác tập số trong mô tả. Nội dung có thể nói về xe khác hoặc thông tin không liên quan, nên không coi là nhãn số chỗ. Regex không tìm hết mọi cách diễn đạt.
- Trong 5.655 tin Chợ Tốt, trường thô `attributes_raw.carseats` thiếu ở 4.630 tin và là `Khác` ở 1.025 tin; trường này không cung cấp trực tiếp số chỗ ở nhóm đang xét.
- Trạng thái kilomet: `zero_unverified` 264, `conflict` 229, `low_review` 330, `high_annual_review` 15, `high_young_review` 8 và `missing` 1. Cần áp dụng quy tắc kilomet của mô hình, không mặc định những giá trị cần rà là đúng.

## File kết quả

- `review_queue.csv`: danh sách 6.194 tin, dấu hiệu thiếu, gợi ý từ tiêu đề và số lượng khớp nghi vấn; không chứa cột giá.
- `title_hints.csv`: 42 tin có gợi ý từ tiêu đề.
- `description_hints.csv`: 62 tin có gợi ý từ mô tả lưu trữ; chỉ lưu số gợi ý, không xuất nội dung mô tả.
- `possible_duplicates.csv`: danh sách ID tin lịch sử khớp theo ảnh hoặc bộ thuộc tính để rà thủ công.
- `model_counts.csv`, `configuration_counts.csv`: thống kê hãng/dòng và cấu hình.
- `summary.json`, `review_summary.json`, `description_summary.json`: thống kê, hash và giới hạn.

Chưa tự điền số chỗ, chưa xác nhận tin trùng và chưa tạo Test độc lập. Muốn sử dụng để đánh giá, cần cố định mô hình và chính sách chọn trước, rà bằng chứng số chỗ, kiểm tra xe đăng lại và lịch sử đã xem, rồi công bố phương pháp, mức bao phủ và các giới hạn. Không có dấu hiệu trùng theo các quy tắc trên cũng không chứng minh một tin là độc lập.
