# Dữ liệu development đã xử lý

Dataset: `used-cars-v1-e2136ec181400003`; nguồn `used-cars-v1-dec485021d010071`.

- `train.csv` và `validation.csv`: giữ nguyên phân vai cũ, đã chuẩn hóa theo quy tắc có lưu.
- `quarantine.csv`: tin có cờ mâu thuẫn hoặc thuộc cặp nghi trùng; chưa khẳng định là sai.
- `changes.csv`: từng giá trị đã chuẩn hóa và lý do; `inputs/` lưu bản nguồn/quy tắc.
- `observations.csv` và `excluded.csv`: bản dataset tương thích schema lưu trữ của dự án.
- `cleaning_summary.json`, `quality.md`, `manifest.json`: thống kê, hash và provenance.

Dữ liệu chỉ gồm Train/Validation lịch sử, đã dùng cho phát triển. Tập Test cũ không nằm trong dataset này và đã được xem. Cần hoàn thành usage ledger, bảo vệ các nhóm Test và tạo Test mới trước khi đánh giá khách quan. Không gọi train mặc định với dataset này rồi gọi split ngẫu nhiên là Test độc lập. Chưa điền số thiếu từ dữ liệu toàn tập. Khi huấn luyện/dự đoán về sau phải dùng cùng `cleaning_rules_20261211.normalize_fields`.
