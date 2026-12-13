# Rà soát dữ liệu Train và Validation

Nguồn: dataset `used-cars-v1-dec485021d010071`, split
`group-a8b86ddc17b8a764`. Chỉ rà 33.762 dòng Train và 7.233 dòng Validation;
không mở CSV Test. Các cờ là dấu hiệu cần kiểm tra, chưa xác nhận dữ liệu sai.
Một tin có thể có nhiều cờ và nhiều trường thiếu.

## Kết quả

| Nội dung | Số dòng |
| --- | ---: |
| Tổng Train + Validation | 40.995 |
| Thiếu phiên bản (trim) | 18.765 |
| Thiếu dung tích động cơ cần áp dụng | 20.781 |
| Xe điện không áp dụng dung tích động cơ | 1.653 |
| Thiếu loại người bán | 19.891 |
| Kilomet thiếu trong đầu vào mô hình | 5.469 |
| Kilomet mâu thuẫn với trích xuất mô tả | 1.614 |
| Kilomet bằng 0 chưa xác minh | 3.852 |
| Giá mâu thuẫn với trích xuất mô tả | 583 |
| Giá thấp cần rà theo quy tắc nguồn | 428 |
| Số chỗ mâu thuẫn với trích xuất mô tả | 427 |
| Tin cần rà một hoặc nhiều cờ ưu tiên | 8.492 |

Các lý do có thể chồng nhau: không cộng các hàng để ra số tin riêng biệt.
Trích xuất mô tả có thể nhầm ngữ cảnh, ví dụ giá trả trước khác giá xe, nên
cần đối chiếu toàn bộ tin và ảnh chụp gốc trước khi sửa.

## Tin nghi trùng giữa Train và Validation

Có 268 **cặp ứng viên** có cùng hãng, model, năm, nhiên liệu, hộp số, số chỗ
và kilomet gốc sau chuẩn hóa đơn giản. Tất cả có ít nhất một tin với kilomet
mâu thuẫn; không có cặp nào trong danh sách này được tạo bởi cùng URL ảnh.
Một số tiêu đề thể hiện phiên bản khác nhau. Chúng có thể là những xe khác nhau,
không được tự động hợp nhất hoặc khẳng định rò rỉ dữ liệu.

Kiểm tra hình ảnh, mô tả, thời điểm và nguồn. Khi đủ bằng chứng cùng xe, ghi
quyết định và gom toàn bộ tin liên quan vào cùng một nhóm ở phiên bản split mới.
Khi chưa rõ thì cách ly hoặc đánh dấu chưa xác minh. Cần bảo vệ các nhóm Test
đã xem; không dùng các giá trị Test để chọn quyết định làm sạch.

## Danh sách để kiểm tra

| Tệp | Nội dung |
| --- | --- |
| `priority_review.csv` | 8.492 tin kèm lý do, URL, ID, snapshot và dòng nguồn |
| `missing_fields_review.csv` | 32.209 tin thiếu ít nhất một trường trong danh sách theo dõi |
| `cross_split_duplicate_candidates.csv` | 268 cặp nghi trùng giữa Train/Validation |
| `normalization_candidates.csv` | 105 nhóm cách viết tương tự, chỉ là gợi ý |
| `source_evidence.csv` | 5.082 dòng trích xuất từ audit giá/mô tả của dataset nguồn |
| `summary.json` | Số lượng, giới hạn và SHA256 đầu vào/đầu ra |

Ví dụ cách viết cần xem xét là `SantaFe`/`Santa Fe`, `CX5`/`CX 5`/`CX-5`,
`Đăk Lăk`/`Đắk Lắk`. Không áp dụng gợi ý tự động; đặc biệt model và trim
cần xét cùng hãng/dòng xe. 6.045 tin ghi xuất xứ `đang cập nhật` không phải
một nước xuất xứ; cần xử lý như chưa rõ trong phiên bản dữ liệu tiếp theo.
Seller type hiện chỉ có `dealer` hoặc thiếu, nên cần kiểm tra nguồn trước khi
suy ra tỷ lệ người bán cá nhân.

Các dòng bằng chứng được lọc theo observation ID và đối chiếu hash tệp audit
nguồn; chưa đối chiếu toàn bộ HTML. Bằng chứng và link có thể không còn phản
ánh tình trạng hiện tại trên website. Dữ liệu gốc và model chưa bị chỉnh sửa.

## Tạo lại báo cáo trên máy hiện tại

```powershell
cd D:\ML\car-crawler
& '.\.venv\Scripts\python.exe' -m scripts.audit_development_data_20261211
```

Script yêu cầu các CSV split trong repo và `description_audit.csv`,
`price_audit.csv`, `manifest.json` của dataset gốc tại D:\DATA. Script kiểm tra
hash đầu vào và đọc lại số dòng các CSV xuất. Lệnh không huấn luyện mô hình.
