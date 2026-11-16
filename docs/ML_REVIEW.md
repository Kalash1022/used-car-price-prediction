# Rà soát nguồn và lịch sử sử dụng nhóm

Các lệnh này đọc artifact/HTML đã lưu, không gửi HTTP, fit model hoặc chấm lại Test. Cần chạy `prepare-data` sau khi crawler kết thúc để đưa raw mới vào dataset có phiên bản.

## Dựng sổ nhóm

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml build-usage
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-usage --usage-id USAGE_ID
```

`build-usage` quét tất cả phiên bản trong `data/ml`, experiment trong `experiments` và policy/Test trong `data/holdouts`. Có thể đổi gốc bằng `--data-dir` và `--output-dir`. Thư mục artifact chưa hoàn tất gây lỗi, các thư mục staging bắt đầu bằng dấu chấm được bỏ qua.

Sổ phân biệt:

| Vai trò | Ý nghĩa |
| --- | --- |
| seen_accepted / seen_excluded | Từng xuất hiện trong dataset đã chuẩn bị, kể cả bị loại |
| train / validation | Đã dùng trong split của run huấn luyện |
| development | Đã dùng trong CV hoặc refit |
| test_reserved | Được dành riêng làm Test, kể cả chưa chấm |
| test_exposed | Đã có kết quả Test được lưu |
| known_before_holdout | Đã thấy trước cutoff của một policy |

Sổ dùng `group_id` từ source/listing_id để bảo vệ nhóm ngay cả khi `observation_id` thay đổi sau khi CSV crawler được xuất lại. Nếu phiên bị ngắt sau khi ghi kết quả Test, kết quả đó vẫn được xem là đã lộ dù metadata chưa cập nhật. Mọi nhóm Test được dành riêng đều được bảo vệ khỏi dữ liệu phát triển.

Mỗi snapshot ở `data/reviews/usage-<hash>/` có `groups.json`, `summary.json`, `report.md`, bản sao nguồn dùng để suy ra vai trò và manifest/hash. Không lưu lại trọng số model trong sổ. Nội dung giống nhau tạo cùng ID. `verify-usage` kiểm tra độc lập với các file nguồn đang sống.

Sổ chỉ mô tả các artifact có trong những gốc đã quét. Dựng lại sau khi bổ sung dữ liệu, run hoặc Test; dữ liệu raw chưa qua `prepare-data` không được tự động đăng ký. Các dòng bị loại không xác định được nhóm được đếm riêng theo từng phiên bản, không bịa định danh.

## Rà soát HTML và ứng viên đăng lại

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml review-listings --dataset-id DATASET_ID --usage-id USAGE_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-listings --review-id REVIEW_ID
```

Đầu ra ở `data/reviews/listings-<hash>/`:

- `source_evidence.json`: trạng thái metadata/HTML, seller_type, ảnh gallery và key uploader đã băm.
- `duplicate_candidates.json`: cặp tin, lý do, URL bằng chứng, vai trò cũ và dấu hiệu đi qua development/Test.
- `summary.json`, `report.md`, manifest/hash và bản sao HTML/metadata đã dùng.

Chỉ sử dụng HTML khi URL, listing ID, HTTP 200 và thời điểm tải khớp quan sát. Ưu tiên bản HTML đã đóng băng trong dataset; nếu chưa có, sao chép response crawler trước khi phân tích. Thiếu hoặc mâu thuẫn được báo riêng.

Seller được xác nhận `dealer` khi có link hồ sơ salon Bonbanh trong contact box, theo parser hiện có. Không có link thì giữ thiếu; uploader trong đường dẫn ảnh không xác nhận đây là cá nhân hay salon. Báo cáo không xuất tên, số điện thoại hoặc địa chỉ liên hệ.

Hai quy tắc tạo ứng viên:

1. Có cùng URL ảnh xe đầy đủ và brand/model/year đều có, khớp nhau. Chỉ đọc ảnh xe trong gallery/og:image có đường dẫn uploads/users/.../car/...; bỏ logo. URL xuất hiện ở hơn 10 nhóm bị coi là không đặc hiệu.
2. Có cùng tài khoản uploader, brand/model/year/trim/fuel/transmission/body_type/seats/engine_capacity_l/location đều có và khớp, cùng số kilomet **lớn hơn 0**. Thiếu dung tích/trim làm quy tắc này không áp dụng, kể cả một số xe điện; đây là giới hạn độ nhạy.

Không dùng giá hoặc sai số model để tìm cặp. Không dùng kilomet bằng 0 hoặc thiếu như tín hiệu trùng cho quy tắc 2. Mọi cặp vẫn là `needs_review`, không sửa raw, dataset hoặc gộp group_id. Ảnh trùng URL chưa chứng minh ảnh có nội dung giống nhau hoặc cùng xe; đường dẫn khác nhau cũng có thể chứa cùng ảnh. Chưa tải ảnh hoặc nhận diện biển số/VIN.

## Kiểm tra trước khi dùng dataset

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml check-usage --dataset-id DATASET_ID --usage-id USAGE_ID --purpose development --review-id REVIEW_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml check-usage --dataset-id DATASET_ID --usage-id USAGE_ID --purpose fresh-test --review-id REVIEW_ID
```

- `development`: chặn mọi nhóm Test dành riêng/đã xem.
- `fresh-test`: chặn mọi nhóm có trong sổ, kể cả tin từng bị loại.
- Nếu truyền `--review-id`, cách ly thêm các ứng viên nối trực tiếp hoặc gián tiếp với nhóm bị bảo vệ. Việc cách ly không khẳng định chúng là cùng xe.
- Exit code **0** khi toàn bộ dataset qua kiểm tra; **2** khi có nhóm bị chặn; **1** khi lỗi artifact, ID hoặc ledger đã cũ. JSON ghi số nhóm bị chặn. Hàm Python trả thêm danh sách group_id.
- Review phải gắn đúng dataset và ledger. Nếu manifest run/holdout hoặc kết quả Test mới thay đổi, lệnh yêu cầu dựng lại sổ. Không tự cập nhật snapshot lịch sử.

## Xuất tập development và huấn luyện có kiểm tra

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml prepare-development --dataset-id DATASET_ID --usage-id USAGE_ID --review-id REVIEW_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml quality --dataset-id DEVELOPMENT_DATASET_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml check-usage --dataset-id DEVELOPMENT_DATASET_ID --usage-id USAGE_ID --purpose development
```

`prepare-development` xuất phiên bản `data/ml/used-cars-v1-<hash>` mới: giữ nguyên các quan sát còn đủ điều kiện, đưa nhóm Test và ứng viên nối với Test vào `excluded.csv` kèm lý do. Giữ cả danh sách loại cũ, sao chép raw đã đóng băng cùng manifest/CSV nguồn, ledger và review. Policy ghi rõ nguồn, hash, số nhóm đã cách ly và việc chưa gộp xe.

Khi đã có ledger trong thư mục dữ liệu, `train` bắt buộc nhận `--usage-id` và chạy preflight **trước** fit preprocessing, tạo split hoặc model. Ledger cũ hoặc dataset còn nhóm Test gây lỗi. Chạy bằng ID dataset development vừa xuất; nếu ít hơn 500 mẫu, cần chủ động dùng `--allow-small-data` cho thực nghiệm nhỏ.

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml train --dataset-id DEVELOPMENT_DATASET_ID --usage-id USAGE_ID --allow-small-data
```

Không truyền review gắn với dataset cha cho dataset con: việc cách ly từ review cha đã được ghi trong policy của dataset con. Review mới chỉ được dùng khi gắn đúng dataset đang kiểm tra. Preflight được ghi trong manifest run mới. Sau khi tạo run, dựng lại ledger vì registry đã thay đổi.

Các ứng viên nằm hoàn toàn trong development vẫn cần rà soát trước CV; bộ lọc này chỉ cách ly ứng viên nối với nhóm Test lịch sử. Chưa xác nhận hoặc tự gộp các ứng viên còn lại. Split nội bộ trên dữ liệu phát triển từng thấy không thay thế Test độc lập mới.

Kiểm tra `fresh-test` thành công cũng chưa đủ để gọi dữ liệu là Test độc lập: cần policy đã đóng băng **trước thu thập**, cutoff và giới hạn mẫu như [ML_REFIT.md](ML_REFIT.md). Không chốt policy sau khi đã xem dữ liệu rồi dùng kết quả preflight thay cho điều kiện đó.

## Kiểm thử

```powershell
& '.\.venv\Scripts\python.exe' -m unittest tests.test_ml_usage tests.test_ml_listing_review
```

Kiểm tra bảo vệ Test qua thay đổi observation ID; CV/refit/policy và Test cũ/mới; kết quả đã ghi trước metadata; ledger cũ; đóng băng/hash; zero/missing mileage; logo/tên file không tạo cặp; target poisoning; cặp qua development/Test và cách ly bắc cầu.
