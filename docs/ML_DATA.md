# Chuẩn bị dataset ML xe cũ

Rà soát người bán, ứng viên xe đăng lại và sổ nhóm Train/Test: [ML_REVIEW.md](ML_REVIEW.md). Khi đã có Test lịch sử, dùng `prepare-development` và `train --usage-id` để loại nhóm được bảo vệ trước khi fit.

Đợt 1 triển khai schema, lọc dữ liệu và kiểm toán chất lượng. Phần split, preprocessing, baseline và Linear Regression ở đợt 2 được hướng dẫn trong [ML_TRAINING.md](ML_TRAINING.md).

## Chạy trong PowerShell

Từ thư mục `D:\ML\car-crawler`:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml prepare-data --run-id 20261110_232123_763260_59e0ae
```

Lệnh in JSON chứa `dataset_id`, đường dẫn, số đầu vào/được giữ/bị loại và các lý do/cờ rà soát. Dùng ID vừa nhận để kiểm tra hash và tái tạo báo cáo:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml quality --dataset-id DATASET_ID
```

Thay `DATASET_ID` bằng giá trị được in ra. Gộp nhiều snapshot bằng cách lặp `--run-id`:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml prepare-data --run-id SNAPSHOT_1 --run-id SNAPSHOT_2
```

Không truyền `--run-id` sẽ dùng tất cả CSV raw nằm trực tiếp trong `data/raw`. Có thể dùng `--data-dir` để chọn một thư mục dữ liệu crawler khác. Chỉ chạy chuẩn bị dữ liệu sau khi lượt crawl kết thúc; nếu đầu vào thay đổi giữa lúc xử lý, lệnh báo lỗi để chạy lại.

## Đầu ra

```text
data/ml/used-cars-v1-<hash>/
  manifest.json       # Chính sách, phiên bản schema/code, hash đầu vào/đầu ra
  observations.csv    # Quan sát đủ điều kiện, một quan sát mới nhất/nhóm tin
  excluded.csv        # Quan sát bị loại, lý do và chi tiết lỗi
  quality.json        # Báo cáo máy đọc được
  quality.md          # Báo cáo để đọc trong VS Code
  inputs/             # Bản sao chính xác các raw CSV/response đã dùng
```

Raw và các CSV processed cũ không bị ghi lại bởi hai lệnh ML. Manifest bao gồm hash raw CSV và HTML/metadata đã dùng để bổ sung thông tin. Đường dẫn trong manifest tính tương đối từ thư mục dữ liệu, không phụ thuộc tên tài khoản Windows.

Dataset lưu bản sao đầu vào ở `inputs/`, kiểm tra bằng hash trước khi công bố và khi chạy `quality`. Vì vậy việc crawler xuất lại CSV khi resume không làm mất raw đúng phiên bản mà dataset trước đã sử dụng. `archived_path` trong manifest trỏ đến bản sao bên trong dataset.

ID dataset được tính từ đầu vào, chính sách và hash các module xử lý liên quan. Chạy lại cùng điều kiện trả cùng dataset và nội dung. Khi dữ liệu hoặc logic thay đổi, tạo một ID mới. Nếu `observations.csv` hoặc `excluded.csv` đã bị sửa, lệnh `quality` và việc dùng lại dataset đều báo lỗi hash. Báo cáo chất lượng có thể tái tạo từ dataset đã đóng phiên bản.

## Schema crawler phiên bản 2

Bốn cột mới được thêm sau 18 cột hiện có:

| Cột | Giá trị | Bằng chứng / quy tắc |
| --- | --- | --- |
| `condition` | `used`, `new` hoặc thiếu | Nhãn nguồn rõ ràng; không giải mã số/code chưa biết |
| `seats` | Số nguyên dương hoặc thiếu | Số chỗ ghi trên nguồn |
| `engine_capacity_l` | Số lít dương hoặc thiếu | Chỉ parse đơn vị L/cc/cm3 rõ ràng; giá trị số trực tiếp chỉ khi trường đã được định nghĩa bằng lít |
| `trim` | Chuỗi hoặc thiếu | Trường phiên bản trực tiếp; với Bonbanh, phần nằm giữa hãng/model đã biết và năm ở cuối tiêu đề |

Xe điện có dung tích để trống và `engine_capacity_status=not_applicable` ở dataset ML. Xe xăng/dầu/hybrid chưa có dung tích dùng trạng thái `missing`.

Các JSON trong SQLite cũ vẫn đọc được vì không cần đổi cấu trúc bảng. Khi xuất dữ liệu crawler cũ bằng lệnh `export`, các cột mới có thể trống vì normalized JSON cũ chưa có trường đó. Để tái trích xuất từ raw, dùng `prepare-data`; lệnh này không sửa SQLite cũ.

Với Bonbanh, liên kết salon trong `.contact-box` có thể nằm ở `/salon-...` hoặc subdomain `<salon>.bonbanh.com`. Không suy ra người bán cá nhân khi không tìm thấy salon. Dataset cũ có thể lấy lại loại người bán từ HTML đã lưu sau khi kiểm tra URL, ID và thời điểm metadata khớp với quan sát gốc; các file này được ghi vào manifest.

Parser Bonbanh cũng đọc thẻ `<base href>` cùng host khi giải link tương đối ở trang phân trang. Điều này tránh tạo URL sai dạng `/oto/xe-...` rồi bị chuyển về trang chủ. Snapshot tạo trước bản sửa vẫn giữ nguyên hàng đợi; khi gặp lỗi này ở lượt cũ, tạo lượt crawl mới thay vì tiếp tục hàng đợi URL sai.

## Chính sách tập ML đầu tiên

- Chỉ giữ `condition=used` và số chỗ 4–9; tình trạng hoặc số chỗ chưa rõ được loại với lý do riêng.
- Giá, năm, kilomet và đơn vị phải hợp lệ. `crawl_time` bắt buộc có timezone; không thay thời điểm thiếu bằng thời gian chạy lệnh.
- `car_age = năm quan sát theo UTC+7 - năm sản xuất`. Năm sau thời điểm quan sát được loại, không tự kẹp tuổi âm về 0.
- Kilomet thiếu khác kilomet bằng 0. `mileage_per_year` để trống khi tuổi bằng 0 hoặc kilomet thiếu.
- Giá trị nhỏ bất thường được giữ nguyên. Cờ `older_vehicle_low_mileage` đánh dấu xe tuổi >= 2 với kilomet < 1.000; đây là quy tắc rà soát cố định, không phải kết luận dữ liệu sai.
- Nhóm tin dựa trên `(source, listing_id)`. Giữ quan sát đủ điều kiện mới nhất theo thời điểm thực; quan sát đủ điều kiện cũ hơn ghi `duplicate_listing`. `first_seen_at` giữ thời điểm đầu tiên trong các snapshot đầu vào có thời gian hợp lệ.
- Khi bằng thời điểm, chọn theo `observation_id` ổn định. `observation_id` nhận diện snapshot/nguồn/ID/dòng raw; `group_id` ổn định giữa snapshot.
- Các xe giống hãng/model/năm vẫn là nhóm riêng nếu khác ID. Chưa có nhận diện cùng xe đăng lại dưới ID khác hoặc khác nguồn.
- Từng dòng có `snapshot_id`, `source_file`, `source_row` và `response_file` nếu có dùng HTML để truy vết.

`excluded.csv` có thể ghi nhiều lý do cho một quan sát. Tổng số lần xuất hiện lý do không nhất thiết bằng số dòng bị loại. Báo cáo phân biệt tổng quan sát đầu vào với số tin/nhóm được giữ và có tỷ lệ thiếu trên cả đầu vào lẫn tập sau lọc.

## Nghiệm thu snapshot cũ

Snapshot `20261110_232123_763260_59e0ae`:

- Đầu vào 9, giữ 7, loại 2 (`not_used=1`, `seats_out_of_scope=1`).
- Tin `6620496`: `mileage=25`, `car_age=3`, có cờ `older_vehicle_low_mileage`.
- Tin xe mới `6923142` và xe khách 29 chỗ `6760690` nằm trong danh sách loại.

## Đối chiếu cờ kilomet thấp với nguồn

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml audit-data --dataset-id used-cars-v1-12e09571ff2a2684
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-audit --audit-id AUDIT_ID
```

Audit dùng CSV raw trong archive của dataset và HTML cùng URL/ID/thời điểm nếu có, sao chép chứng cứ kèm hash vào `data/audits/<audit_id>/`. Kết quả gồm `low_mileage.csv`, `summary.json`, `report.md`, `manifest.json` và `inputs/`. Nếu HTML thiếu, hỏng hoặc metadata khác quan sát, audit báo trạng thái đó; không giả định là đã xác nhận.

Khớp nguồn chỉ xác nhận việc trích xuất; kilomet thực tế vẫn cần xác minh. Không tự nhân 1.000, sửa số 0, loại mẫu hoặc thay dataset/model. Audit không dùng giá hoặc sai số để thay quy tắc lọc. Kết quả đối chiếu dataset hiện tại ở [EXPERIMENT_002.md](EXPERIMENT_002.md).

## Kiểm thử

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
```

Kiểm thử bao gồm schema/đơn vị, thiếu/0, xe điện, ranh giới năm theo UTC+7, raw sai, lọc phạm vi, quan sát lặp, metadata khác thời điểm, hash, khả năng tái tạo và các kiểm thử crawler hiện có.

CLI trả 0 khi tạo/kiểm tra dataset thành công, kể cả dataset rỗng sau lọc; trả 1 khi đầu vào, ID hoặc tính toàn vẹn có lỗi. Dataset rỗng/nhỏ được báo rõ trong kết quả, chưa được dùng để kết luận chất lượng mô hình.

## Tiếp tục dự án

Đọc `docs/PROJECT_STATE.md`, kiểm tra Git và artifact thực tế trước khi tiếp tục. Split, preprocessing, hai baseline, Linear Regression, Tree/Forest và CLI dự đoán đã có; hướng dẫn ở `docs/ML_TRAINING.md`, kết quả thực tế ở `docs/EXPERIMENT_001.md`. Các cột định danh, giá thật và biến suy ra từ giá không trở thành feature mô hình một cách tự động.
