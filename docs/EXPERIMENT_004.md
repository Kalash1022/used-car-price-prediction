# Đợt 004 — Rà soát nguồn và bảo vệ nhóm Test lịch sử

Ngày: **12/11/2026, UTC+7**. Đây là đợt kiểm tra dữ liệu; chưa huấn luyện model mới hoặc chấm lại Test.

## Artifact

| Artifact | ID / đường dẫn | Kết quả |
| --- | --- | --- |
| Dataset nguồn | `used-cars-v1-93934f6496a9f9a6` | 927 quan sát, 647 mẫu hợp lệ, 280 loại |
| Sổ nhóm | `usage-a06cb1c1c6038f57` | 888 nhóm, 15 dataset ở lúc dựng, 4 experiment, 1 holdout |
| Rà soát HTML | `listings-9536fa962b2bde91` | 647 nguồn khớp, 2 cặp nghi vấn |
| Dataset development mới | **`used-cars-v1-d9a04e742f3b0dc5`** | **469 mẫu**, 458 loại, có nguyên nhân và nguồn đóng băng |
| Bằng chứng kiểm tra | `data/reviews/verification_20261112_group_review.json` | Hash, đối soát lọc, khôi phục model và dự đoán |

Sổ/review ở `data/reviews/<id>/`; dataset ở `data/ml/<id>/`. Các artifact dữ liệu vẫn nằm cục bộ, bị Git ignore.

## Người bán và kilomet

- Cả 647 HTML có URL, listing ID và thời điểm khớp quan sát.
- 461 nhãn `dealer` có link salon trong contact box, khớp parser; 186 mẫu không có bằng chứng nên tiếp tục để thiếu. Không có trường hợp phải tự sửa nhãn.
- Cả 647 mẫu có đường dẫn ảnh xe/tài khoản uploader có thể truy vết; key uploader được băm. Key này không dùng để suy ra loại người bán.
- 50 cờ kilomet thấp vẫn chưa được xác minh quãng đường thực tế. Đợt này không thay đổi kilomet hoặc coi khớp nguồn là xác minh xe.

## Hai cặp nghi vấn đăng lại

| Tin | Mẫu xe | Bằng chứng chung | Vai trò cũ |
| --- | --- | --- | --- |
| 7067177 / 7066310 | Toyota Camry 2.5Q 2023 | Cùng uploader, thông số, khu vực; cùng 69.000 km | Test 001 / Train |
| 7027733 / 7028153 | Lexus LX 570 2014 | Cùng uploader, thông số, khu vực; cùng 160.000 km | Train / Train |

Hai cặp không có URL ảnh chung. Số kilomet tròn và thông số giống nhau có thể gặp ở các xe khác nhau cùng salon; bằng chứng hiện tại **chưa xác nhận cùng xe**. Chưa tải/so sánh ảnh, đọc biển số/VIN hoặc liên hệ người bán. Các cặp đều giữ `needs_review`, không tự gộp group_id.

Cặp Camry cho thấy **nguy cơ trùng xe giữa Train và Test cũ**, dù các listing ID khác nhau và phép chia theo ID vẫn disjoint. Vì vậy kết quả thực nghiệm 001 cần được đọc cùng giới hạn này. Giữ nguyên kết quả lịch sử; không loại riêng mẫu đó rồi chấm lại và gọi là Test độc lập.

Cả hai ID Camry nằm trong các nhóm đã biết trước cutoff của Test 003, nên không được chọn vào Test 003. Quy tắc hiện tại chưa tìm được cặp nghi vấn đi qua development và Test 003; điều này không loại trừ các xe đăng lại mà quy tắc chưa nhận ra.

## Sổ nhóm và tập phát triển tiếp theo

Sổ ghi nhận 177 nhóm Test dành riêng và đã xem: 77 ở thực nghiệm 001, 100 ở thực nghiệm 003. Chưa có cùng group_id nào vừa trong development vừa trong Test. Điều này chỉ xác nhận độc lập theo **source/listing_id**.

Dataset mới loại thêm:

- **177 nhóm Test lịch sử**, lý do `historical_test_group`.
- **1 ứng viên Camry trong Train** nối với nhóm Test, lý do `duplicate_candidate_linked_to_test`. Đây là cách ly để rà soát, chưa xác nhận trùng.

Đối soát: **647 − 177 − 1 = 469**; danh sách loại **280 + 177 + 1 = 458**. Từng quan sát còn lại giữ nguyên mọi giá trị so với dataset nguồn. Raw, hai Test và model đã lưu không đổi.

Tập development có 27 hãng, 143 model, 22 năm, 20 khu vực; 132 seller_type thiếu (28,14%); còn 36 cờ kilomet thấp. Chưa đủ 500 mẫu nên thực nghiệm huấn luyện nhỏ phải ghi rõ quy mô.

**Cặp Lexus vẫn ở development và cần xử lý trước CV tiếp theo.** Chưa gọi tập này là tập đã loại hết xe đăng lại. Bộ lọc chỉ cách ly ứng viên nối với Test lịch sử; khi có thêm bằng chứng, có thể đặt ràng buộc nhóm hoặc cách ly phần còn lại trong phiên bản mới.

Ledger đóng băng trước khi xuất dataset development: nó quét 15 phiên bản. Sau xuất có 16 phiên bản, nhưng dataset con không thêm nhóm mới. Preflight với ledger này vẫn hợp lệ vì registry run/Test chưa đổi; dựng lại ledger sau các lần thu thập/thực nghiệm tiếp.

## Lệnh và cơ chế mới

Hướng dẫn đầy đủ: [ML_REVIEW.md](ML_REVIEW.md).

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-usage --usage-id usage-a06cb1c1c6038f57
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-listings --review-id listings-9536fa962b2bde91
& '.\.venv\Scripts\python.exe' -m car_price_ml prepare-development --dataset-id used-cars-v1-93934f6496a9f9a6 --usage-id usage-a06cb1c1c6038f57 --review-id listings-9536fa962b2bde91
& '.\.venv\Scripts\python.exe' -m car_price_ml check-usage --dataset-id used-cars-v1-d9a04e742f3b0dc5 --usage-id usage-a06cb1c1c6038f57 --purpose development
```

Preflight dataset nguồn có review chặn 178 nhóm; dataset development mới qua kiểm tra. Preflight `fresh-test` chặn cả 647 nhóm nguồn vì đều đã thấy. Checkpoint Test mới vẫn phải được chốt trước thu thập theo [ML_REFIT.md](ML_REFIT.md).

Khi có ledger, `train` yêu cầu `--usage-id`, từ chối ledger cũ hoặc dataset còn nhóm Test trước fit preprocessing. Manifest run mới lưu kết quả preflight. Chưa chạy huấn luyện thật trong đợt này vì còn cặp Lexus cần rà soát.

## Đã kiểm tra

- **107 kiểm thử thành công**, thêm 17 ca so với mốc 90.
- Ghi nhận Train/Validation/CV/refit/Test/policy, bảo vệ group_id khi observation_id thay đổi, Test đã ghi trước metadata, ledger cũ và thư mục dở dang.
- Khớp metadata, thiếu seller evidence, ảnh logo/tên file, kilomet thiếu/0, target poisoning, cặp đi qua development/Test, cách ly bắc cầu, snapshot/hash và CLI exit code.
- Dataset con có nguyên nhân loại và input đã đóng băng; `train` chặn trước fit nếu thiếu ledger hoặc còn nhóm bảo vệ. Smoke training trong test dùng dữ liệu tổng hợp và ghi preflight.
- Dữ liệu thật: 469 quan sát khớp nguyên vẹn dataset nguồn; nhóm giữ lại bằng đúng tập nguồn trừ 178 nhóm bị chặn. Tái tạo quality giữ nguyên byte manifest/CSV/quality; gọi prepare-development lại trả cùng phiên bản.
- Khôi phục refit 436 mẫu/3 model và Test 100 nhóm; không chấm Test. Model SHA và file kết quả Test 003 giữ nguyên so với đợt 003.
- Ví dụ Vios vẫn trả 377.571.429 VND; đây là kiểm tra pipeline, không xác nhận giá thực tế.
- `pip check`, `git diff --check` thành công. Không thêm dependency.

## Việc tiếp theo

1. Rà soát thêm bằng chứng cho hai cặp; ưu tiên cặp Lexus trước CV, không lựa chọn theo giá/sai số Test.
2. Mở rộng development theo hãng/model/khu vực ít mẫu, tối đa 100 URL/lượt, delay ít nhất 2 giây, quality sau mỗi lượt. Đưa raw mới qua prepare-data rồi cập nhật ledger/review/dataset development.
3. CV trên development đã kiểm soát nhóm; giữ mọi kết quả Test lịch sử và freeze policy trước khi lấy Test mới. Chỉ xem xét time split khi lịch sử đủ rộng.
