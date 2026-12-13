# Dữ liệu development bổ sung dung tích

Dataset `used-cars-v1-d35c47b5b4f3a7ac`; dẫn xuất `used-cars-v1-e2136ec181400003`.

`train.csv`, `validation.csv` giữ phân vai; `quarantine.csv` không thay đổi. `engine_enrichments.csv` ghi từng tin, dung tích, URL và hash nguồn; `inputs/` lưu quy tắc và bản chụp nguồn. `engine_capacity_origin=reference_inference` cho biết dung tích suy luận theo catalogue, chưa xác minh giấy đăng kiểm/VIN. Giả định năm sản xuất khớp đời mẫu, phiên bản và thị trường đã công bố; các xe không rõ cấu hình giữ thiếu. Không suy ra giá, kilomet hoặc người bán.

Đây chỉ là tập development đã xem; chưa huấn luyện model cho bản này, chưa có Test độc lập. Cần ledger mới để bảo vệ các Test lịch sử trước fit.
