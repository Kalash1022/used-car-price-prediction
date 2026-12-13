# Giải thích mã nguồn và luồng hoạt động dự án

Tài liệu mô tả mã nguồn trong workspace tại ngày 12/12/2026, đã cập nhật khi thêm KNN và tách thư mục model. Các file kết quả và notebook được tạo ở những thời điểm khác có thể dùng cấu hình khác. Mục tiêu là giúp đọc mã; không phải mọi file trong repo đều được chạy mỗi khi dự đoán.

## 1. Bài toán và sơ đồ chung

Dự án dự đoán **giá rao bán** của ô tô **đã qua sử dụng, 4–9 chỗ**, theo thông tin tại thời điểm định giá. Đây là bài toán **hồi quy**: đầu ra là một số tiền liên tục. Giá rao không nhất thiết là giá giao dịch thực tế.

```mermaid
flowchart TD
  A[Nguồn Bonbanh / Chợ Tốt / dữ liệu đã thu thập] --> B[Spider + parser: trích thông tin]
  B --> C[Chuẩn hóa, kiểm tra, lưu nguồn và CSV]
  C --> D[Chuẩn bị dataset: lọc, truy vết, đặc trưng]
  D --> E[Chia theo nhóm tin: Train / Validation / Test]
  E --> F[Fit tiền xử lý trên Train]
  F --> G[Fit baseline, tuyến tính, Ridge, Decision Tree, KNN tùy chọn]
  G --> H[Chọn theo MAE trên Validation]
  H --> I[Lưu model + tiền xử lý + thông tin thí nghiệm]
  I --> J[Đọc thông tin xe từ JSON và dự đoán]
  H --> K[Đánh giá Test khi chủ động yêu cầu]
```

Hai đường chính dùng các package khác nhau:

- `python -m car_crawler ...`: thu thập dữ liệu.
- `python -m car_price_ml ...`: chuẩn bị dữ liệu, huấn luyện, đánh giá và dự đoán.

`python -m ...` tìm `__main__.py` trong package rồi gọi `main()`; `argparse` đọc các tham số lệnh. Các file `__init__.py` đánh dấu/tổ chức package hoặc xuất tên dùng chung; chúng không phải là thuật toán huấn luyện riêng.

## 2. Luồng crawler từng bước

1. `car_crawler/main.py` đọc lệnh `crawl`, chọn nguồn và cấu hình; tạo ID lượt crawl hoặc đọc checkpoint nếu `--resume`.
2. Spider cung cấp URL bắt đầu, giới hạn host và quy tắc URL. `Engine` đưa URL vào hàng đợi.
3. `Downloader` kiểm tra phạm vi host, `robots.txt`, nhịp gửi yêu cầu, timeout và retry. Nếu bị chặn thì engine có cơ chế dừng. Phản hồi nguồn được lưu để truy vết.
4. Parser đọc HTML/JSON, trả ra danh sách tin và/hoặc URL tiếp theo. Cấu trúc trang thay đổi có thể khiến parser không nhận diện được.
5. Pipeline chuẩn hóa từng tin và kiểm tra tính hợp lệ; tin không hợp lệ được ghi cùng lý do. Checkpoint theo dõi trạng thái URL và tiến độ, CSV được xuất theo snapshot.

`--max-pages 100` giới hạn số lượt URL/trang engine xử lý, không cam kết thu được 100 tin xe. `--delay 2` đặt khoảng chờ tối thiểu theo cấu hình; `robots.txt` có thể yêu cầu chờ lâu hơn. Cấu hình mặc định trong `settings.py` là 1 giây, do đó các lượt theo thỏa thuận dự án cần truyền `--delay 2`.

### Các file crawler

| File | Chức năng |
|---|---|
| `car_crawler/__main__.py`, `car_crawler/main.py` | Điểm vào CLI; đọc `crawl`, `runs`, `export`, tạo/chạy lượt crawl. |
| `car_crawler/config/settings.py` | Dataclass chứa giới hạn trang, delay, timeout, retry, user agent và kiểm tra tham số. |
| `car_crawler/core/engine.py` | Bộ điều phối vòng lặp URL → tải → parse → pipeline → lưu checkpoint/xuất snapshot. |
| `car_crawler/core/downloader.py` | Gửi HTTP bằng `requests`, kiểm tra robots và host, xử lý redirect, retry, giới hạn kích thước phản hồi. |
| `car_crawler/core/rate_limiter.py` | Điều tiết khoảng cách giữa các yêu cầu theo nguồn. |
| `car_crawler/core/retry.py` | Quy tắc chờ và gợi ý thử lại khi máy chủ tạm thời không đáp ứng. |
| `car_crawler/core/response.py` | Cấu trúc phản hồi HTTP và kết quả parser, gồm tin và URL. |
| `car_crawler/core/scheduler.py` | Quản lý URL chờ crawl dựa trên checkpoint và giới hạn. |
| `car_crawler/spiders/base_spider.py` | Lớp cơ sở định nghĩa giao diện và kiểm tra phạm vi spider. |
| `car_crawler/spiders/bonbanh.py` | Cấu hình URL, host và parser Bonbanh. |
| `car_crawler/spiders/chotot.py` | Cấu hình nguồn Chợ Tốt và phạm vi URL ô tô. |
| `car_crawler/spiders/other_site.py` | Spider JSON-LD tổng quát, cần URL bắt đầu do người dùng cung cấp. |
| `car_crawler/spiders/__init__.py` | Đăng ký tên nguồn với lớp spider tương ứng. |
| `car_crawler/parsers/bonbanh_parser.py` | Đọc danh sách/chi tiết Bonbanh, liên kết phân trang và dấu hiệu người bán khi có bằng chứng. |
| `car_crawler/parsers/chotot_parser.py` | Trích thông tin tin xe từ cấu trúc phản hồi của Chợ Tốt. |
| `car_crawler/parsers/other_parser.py` | Trích dữ liệu có cấu trúc JSON-LD từ nguồn tổng quát. |
| `car_crawler/parsers/common.py` | Hàm chung để đọc HTML, phân trang và báo lỗi parse. |
| `car_crawler/pipelines/pipeline.py` | Nối chuẩn hóa và kiểm tra, tách tin chấp nhận/từ chối. |
| `car_crawler/pipelines/normalizer.py` | Chuyển dữ liệu nguồn về kiểu và tên trường thống nhất. |
| `car_crawler/pipelines/validator.py` | Kiểm tra tính hợp lệ của tin đã chuẩn hóa. |
| `car_crawler/pipelines/vehicle.py` | Hàm phụ xử lý các thông tin mô tả xe như phiên bản. |
| `car_crawler/pipelines/csv_writer.py` | Xuất CSV của snapshot và CSV tổng hợp. |
| `car_crawler/storage/checkpoint.py` | Lưu lượt chạy, URL, kết quả và tiến độ vào SQLite để tiếp tục hoặc xuất lại. |
| `car_crawler/storage/lock.py` | Khóa workspace để tránh các tiến trình cùng ghi checkpoint. |
| `car_crawler/storage/seen.py` | Hỗ trợ theo dõi URL/tin đã gặp. |
| `car_crawler/utils/logger.py`, `text.py`, `url.py` | Ghi log; làm sạch/chuẩn hóa chữ; chuẩn hóa URL và nguồn gốc URL. |

`main.py` và `spider.py` ở thư mục gốc đều là điểm vào tiện ích gọi `car_crawler.main.main()`. Chúng không định nghĩa một crawler thứ hai.

## 3. Từ dữ liệu nguồn đến ba tập

### 3.1 Chuẩn bị và kiểm tra

`car_price_ml/data.py` xây dựng quan sát theo schema ML, giữ nguồn gốc, thời điểm và lý do loại; `quality.py` tổng hợp chất lượng. Dataset có phiên bản và manifest/hash để truy vết. Các bản dẫn xuất và script nhập Chợ Tốt của dự án có thêm quy tắc riêng: xem phần script bên dưới và manifest của đúng dataset đang xét.

Quy tắc phạm vi chính: xe cũ, số chỗ trong 4–9 và các trường cần thiết hợp lệ. Không tự coi số chỗ thiếu là một giá trị đã biết. Tùy bản dữ liệu, thông số được bổ sung phải theo quy tắc và bằng chứng được lưu. Dữ liệu không đạt phạm vi được ghi lý do loại thay vì âm thầm đưa vào huấn luyện.

Hai đặc trưng được tính từ thời điểm quan sát hoặc định giá theo UTC+7:

```text
car_age = năm tại thời điểm quan sát theo UTC+7 − năm sản xuất
mileage_per_year = mileage / car_age, nếu mileage có giá trị và car_age > 0
```

Ví dụ xe năm 2018 được định giá ngày 16/11/2026 UTC+7 có `car_age = 8`. Dự án tính theo năm, không tính chính xác theo tháng sản xuất. Xe điện có trạng thái dung tích động cơ không áp dụng; kilomet thiếu khác với kilomet bằng 0. Các cờ kilomet thấp dùng để rà soát, không tự chứng minh tin sai.

### 3.2 Chia theo nhóm

`splitting.py` mặc định xáo trộn **nhóm tin** với seed 42 và phân chia theo tỷ lệ 70/15/15. Các quan sát cùng `group_id` không được xuất hiện ở nhiều tập:

- **Train:** học thông số tiền xử lý và mô hình.
- **Validation:** so sánh cấu hình, chọn mô hình.
- **Test:** kiểm tra cuối sau khi chốt mô hình và quy trình.

Nhóm được xác định từ thông tin định danh nguồn/tin; cùng một chiếc xe đăng bằng ID khác vẫn có thể lọt qua, cần rà soát riêng. Chia theo nhóm cũng không tự biến dữ liệu cũ thành dữ liệu độc lập theo thời gian.

Ví dụ bộ chia hồi cứu đã xuất trong workspace: `data/partitions/group-3a65f6f44dbb8282-retrospective-v3/` có `train.csv` 32.564 dòng, `validation.csv` 4.496 dòng, `test.csv` 2.371 dòng. Đây là cách chia hồi cứu riêng, không phải kết quả mặc định 70/15/15 và Test này đã liên quan đến lịch sử phát triển. Tập được dự trữ ở `data/reserved_tests/reserved-seats-20261212-v1/` cần tiếp tục xác minh; không mặc định coi toàn bộ là Test độc lập đã sẵn sàng.

### 3.3 Tiền xử lý: `preprocessing.py`

Lớp `Preprocessor` có hai thao tác khác nhau:

1. `fit(train_rows)`: học trung vị, trung bình, độ lệch chuẩn và danh sách danh mục **chỉ từ Train**.
2. `transform(rows)`: dùng các giá trị đã học để biến Train, Validation, Test hoặc xe mới thành ma trận số. Không học lại từ Validation/Test.

Đặc trưng số: `car_age`, `mileage`, `mileage_per_year`, `engine_capacity_l`, `seats`. Giá trị số thiếu được điền trung vị Train; nếu một cột không có giá trị nào thì code dùng 0. Mỗi cột còn có cờ `_missing` cho biết ban đầu có thiếu không. Chuẩn hóa giá trị sau khi điền:

```text
z = (giá trị sau điền − trung bình Train) / độ lệch chuẩn Train
```

Nếu độ lệch chuẩn bằng 0, code dùng 1 để tránh chia 0. Các cột phân loại như hãng, model, nhiên liệu, hộp số, địa điểm được one-hot: mỗi loại thành cột 0/1. Mặc định nhóm đủ phổ biến có ít nhất 5 mẫu Train; `MISSING` là thiếu, `OTHER` là loại hiếm đã gặp khi fit, `UNKNOWN` là loại chưa gặp khi fit.

Ví dụ: nếu trung vị kilomet của Train là 60.000, một xe thiếu kilomet được điền 60.000 **trong ma trận đầu vào** và có `mileage_missing = 1`; một xe ghi 0 km có giá trị 0 và `mileage_missing = 0`. Con số 60.000 chỉ là ví dụ, mỗi lượt train lưu trung vị riêng. Xem thêm chính sách đầu vào được lưu cùng từng model trong `feature_policy_20261211.py`.

## 4. Huấn luyện và các công thức

`training.py` nạp dataset/split, kiểm tra ràng buộc sử dụng dữ liệu, fit tiền xử lý trên Train, fit từng mô hình, tính điểm Validation, chọn theo MAE và lưu artifact. Thêm `--include-knn` để tính thêm KNN. Lệnh `train` thông thường không tự đánh giá Test; lệnh `evaluate` mặc định chọn Validation và chỉ dùng Test nếu chỉ định rõ.

### 4.1 Hai baseline trung vị: `models/baseline/model.py`

- `global_median`: dự đoán trung vị giá của toàn bộ Train cho mọi xe.
- `grouped_median`: tìm trung vị nhóm **hãng + model** nếu có ít nhất 20 mẫu; nếu không đủ, dùng trung vị hãng nếu đủ 20 mẫu; nếu vẫn không đủ, dùng trung vị toàn Train. Ngưỡng có thể cấu hình.

Baseline là mốc so sánh đơn giản. Chúng không dùng trực tiếp năm và số kilomet, nên thay hai giá trị này vẫn có thể ra cùng giá.

### 4.2 Linear Regression: `models/linear/model.py`

Mô hình dự đoán tổng tuyến tính từ các đặc trưng sau xử lý:

```text
y_hat = Xw + b
L(w,b) = (1/n) Σ(y_hat_i − y_i)² + λ Σw_j²
∂L/∂w = (2/n) Xᵀ(Xw + b − y) + 2λw
∂L/∂b = (2/n) Σ(y_hat_i − y_i)
w ← w − learning_rate × ∂L/∂w
b ← b − learning_rate × ∂L/∂b
```

`X` là ma trận đặc trưng, `w` là hệ số, `b` là hệ số chặn, `λ` là Ridge; code không phạt hệ số chặn. Đây là **batch gradient descent**: mỗi vòng tính gradient từ cả Train. Code khởi tạo hệ số bằng 0, lưu lịch sử loss và dừng nếu norm gradient đủ nhỏ hoặc hết số vòng. Nhánh huấn luyện thông thường đổi nhãn VND sang triệu đồng để tối ưu rồi đổi kết quả về VND. `learning_rate` mặc định 0,03, tối đa 10.000 vòng, Ridge mặc định 0; hết số vòng không đồng nghĩa đã hội tụ.

Trong run mới, `linear_regression` dùng `ridge=0`, còn `ridge_regression` dùng hệ số dương mặc định 0,01; hai model fit và có điểm riêng. Hai thư mục `ordinary/` và `ridge/` chứa lớp tương ứng, cùng dùng công thức/gradient chung ở `linear/model.py`. Run lịch sử có thể lưu tên `linear_regression` với Ridge khác 0, cần xem `params.ridge` trong artifact. Một số script thử nghiệm riêng dùng biến đổi log giá; không mặc định đồng nhất chúng với `train` thông thường.

### 4.3 Decision Tree Regression: `models/tree/model.py`

Cây chia dữ liệu nhiều lần bằng điều kiện trên đặc trưng, ví dụ một nhánh `car_age <= ngưỡng`. Với các ngưỡng ứng viên, code chọn phép chia làm giảm tổng sai số bình phương trong hai nhóm:

```text
SSE(nút) = Σ(y_i − trung_bình_y_của_nút)²
điểm chia = SSE(nhánh trái) + SSE(nhánh phải)
```

Ở lá, cây dự đoán trung bình giá của các mẫu Train thuộc lá. Cây mặc định giới hạn `max_depth = 8`, `min_samples_leaf = 2` trong CLI; các script có thể thử độ sâu khác. Cây phân đoạn nên thay năm hoặc kilomet một ít có thể vẫn nằm cùng lá và cho cùng giá. Cây sâu hơn có thể học chi tiết hơn nhưng cũng dễ khớp quá mức; không có quy tắc độ sâu phải chẵn hoặc lẻ.

Các thuật toán trên tự cài bằng Python/NumPy. Random Forest đã được khôi phục trong `models/forest/model.py`: mỗi cây fit trên một mẫu bootstrap, mỗi nút xét các đặc trưng được chọn ngẫu nhiên và kết quả rừng là trung bình dự đoán các cây. Dùng `--include-forest` để thêm vào train; thay đổi khôi phục chưa được kiểm thử trong lượt này.

### 4.4 KNN hồi quy: `models/knn/model.py`

KNN lưu ma trận đặc trưng cùng giá Train. Khi dự đoán, code tính khoảng cách Euclid từ xe mới đến các mẫu Train sau cùng phép tiền xử lý, tìm `k` mẫu gần nhất và lấy trung bình giá của chúng. Nếu bằng khoảng cách tại ranh giới, ưu tiên theo thứ tự dòng Train. Dùng `--include-knn --knn-neighbors 5` để bổ sung KNN vào một lượt train; mặc định không chạy KNN. Phần đánh giá Train có thể chọn chính mẫu đang xét làm láng giềng, nên cần xem Validation để so sánh. Model có thể lớn và tính chậm vì phải lưu và so sánh với Train. Các cột one-hot và đặc trưng số ảnh hưởng cách tính khoảng cách. Chưa có kết quả KNN mới trong tài liệu này.

## 5. Đánh giá và dùng mô hình

### 5.1 Metric: `evaluation.py`

Với giá thật `y_i`, giá dự đoán `ŷ_i`, số mẫu `n`, trung bình giá thật `ȳ`:

```text
MAE  = (1/n) Σ |y_i − ŷ_i|
RMSE = sqrt((1/n) Σ (y_i − ŷ_i)²)
R²   = 1 − Σ(y_i − ŷ_i)² / Σ(y_i − ȳ)²
```

MAE là sai số tuyệt đối trung bình, càng thấp càng tốt; ví dụ MAE 100 triệu có nghĩa sai lệch tuyệt đối trung bình 100 triệu trên tập được đo, không bảo đảm sai lệch mỗi xe. RMSE nhạy hơn với các sai số rất lớn. R² gần 1 tốt hơn; có thể âm, và code ghi không xác định nếu quá ít mẫu hoặc giá thật không thay đổi. Không so sánh số liệu từ các tập khác nhau như thể cùng điều kiện.

### 5.2 Dự đoán một xe

Luồng thực tế: `car_price_ml/__main__.py` → `main.py` đọc `predict` → `prediction.py` kiểm tra JSON và thời điểm → tải bundle theo `run-id` → khôi phục tiền xử lý/model → biến xe thành đặc trưng → trả dự đoán VND và thông tin đi kèm. Model và cách điền giá trị được lấy từ bundle, không huấn luyện lại khi dự đoán.

Ví dụ hiện có trong `examples/predict_car.json` là Toyota Fortuner 2018, 7 chỗ, 12.000 km, định giá ngày 16/11/2026. JSON bắt buộc đúng cú pháp: khóa phải trong dấu nháy kép, không viết dòng chú thích `//`, không có dấu phẩy thừa. `--model` có thể chọn `global_median`, `grouped_median`, `linear_regression`, `ridge_regression`, `decision_tree`, `random_forest`, `knn`; model phải có trong run đó. Nếu không chọn, code dùng mô hình được lưu là đã chọn. Run cũ chưa chứa KNN hoặc tên `ridge_regression` mới.

## 6. Danh mục các file ML

| File | Chức năng |
|---|---|
| `car_price_ml/__main__.py`, `main.py` | Điểm vào và CLI cho prepare, quality, split, train, evaluate, predict, CV, refit và các bước kiểm soát. |
| `car_price_ml/data.py` | Đọc nguồn, chuẩn hóa quan sát, lọc phạm vi, tính đặc trưng, tạo dataset có phiên bản. |
| `car_price_ml/quality.py` | Đọc tập dữ liệu và tổng hợp chất lượng, thiếu, phạm vi, độ phủ. |
| `car_price_ml/cleaning_rules_20261211.py` | Các quy tắc làm sạch được đóng phiên bản ngày 11/12. |
| `car_price_ml/feature_policy_20261211.py` | Áp dụng chính sách đặc trưng đầu vào đã chọn cho dữ liệu/model tương ứng. |
| `car_price_ml/splitting.py` | Tạo/lưu/kiểm tra phân chia theo nhóm tin. |
| `car_price_ml/preprocessing.py` | Fit và áp dụng điền thiếu, chuẩn hóa số, one-hot phân loại. |
| `car_price_ml/models/baseline/model.py` | Hai baseline trung vị toàn bộ và theo nhóm. |
| `car_price_ml/models/linear/model.py` | Công thức loss, gradient và bộ giải chung bằng NumPy. |
| `car_price_ml/models/linear/ordinary/model.py` | Hồi quy tuyến tính đa biến không Ridge. |
| `car_price_ml/models/linear/ridge/model.py` | Hồi quy tuyến tính đa biến với Ridge dương. |
| `car_price_ml/models/tree/model.py` | Cây hồi quy tự xây bằng phép chia giảm SSE. |
| `car_price_ml/models/knn/model.py` | KNN hồi quy với khoảng cách Euclid và trung bình k láng giềng. |
| `car_price_ml/models/serialization.py` | Đóng gói/khôi phục các loại model được hỗ trợ. |
| `car_price_ml/training.py` | Điều phối fit, dự đoán Validation, chọn model, lưu/đánh giá run. |
| `car_price_ml/evaluation.py` | MAE, RMSE, R², thống kê theo nhóm. |
| `car_price_ml/prediction.py` | Kiểm tra xe đầu vào, tải bundle và dự đoán. |
| `car_price_ml/cross_validation.py` | CV theo nhóm trên phần development, fit lại tiền xử lý từng fold, không dùng Test nguồn. |
| `car_price_ml/refitting.py` | Fit lại ứng viên CV đã chọn trên development; lưu và kiểm tra artifact. |
| `car_price_ml/holdout.py` | Chính sách và tạo/kiểm tra holdout theo nhóm mới. |
| `car_price_ml/holdout_evaluation.py` | Đánh giá model refit trên holdout theo chính sách đã chốt. |
| `car_price_ml/usage.py` | Ledger lịch sử sử dụng nhóm, bảo vệ nhóm Test đã đăng ký. |
| `car_price_ml/listing_review.py` | Rà soát bằng chứng tin và ứng viên có khả năng liên quan/trùng. |
| `car_price_ml/development.py` | Tạo dataset development theo lịch sử sử dụng và kết quả rà soát. |
| `car_price_ml/audit.py` | Audit dữ liệu và bằng chứng truy vết. |
| `car_price_ml/provenance.py` | Thu thập/kiểm tra thông tin nguồn và chuỗi truy vết. |
| `car_price_ml/artifacts.py` | Các tiện ích ghi/kiểm tra artifact. |

## 7. Các script hỗ trợ và thí nghiệm

Script là chương trình phục vụ một lần xử lý/xuất/thử nghiệm cụ thể; chúng không tự động chạy chỉ vì gọi `predict`. Ngày trong tên thể hiện ngữ cảnh lịch sử, nên đọc tham số và đường dẫn đầu vào trước khi dùng lại.

| File hoặc nhóm file | Mục đích |
|---|---|
| `scripts/import_chotot_data.py`, `inventory_chotot_evidence.py` | Nhập dữ liệu Chợ Tốt và kiểm kê bằng chứng nguồn. |
| `scripts/build_chotot_supplements.py`, `prepare_chotot_training.py`, `report_chotot_training.py` | Chuẩn bị phần bổ sung và dữ liệu/báo cáo của lượt huấn luyện Chợ Tốt. |
| `scripts/prepare_data_20261211.py`, `clean_development_20261211.py` | Chuẩn bị và làm sạch dataset development của đợt 11/12. |
| `scripts/enrich_engine_references_20261211.py` | Bổ sung thông tin động cơ theo quy tắc và nguồn tham chiếu của đợt đó. |
| `scripts/export_mileage_median_20261211.py` | Xuất dữ liệu/kết quả gắn với xử lý trung vị kilomet. |
| `scripts/build_retrospective_split_20261211.py`, `export_split_csv.py` | Xây bộ chia hồi cứu và xuất các tập CSV. |
| `scripts/audit_development_data_20261211.py`, `audit_data_available_20261212.py`, `audit_data_available_excluded_20261212.py` | Rà soát dữ liệu development, dữ liệu sẵn có và nhóm bị loại. |
| `scripts/audit_missing_seats_20261212.py`, `audit_seat_source_hints_20261212.py`, `summarize_missing_seats_20261212.py` | Rà soát, tổng hợp tin thiếu số chỗ và dấu hiệu tại nguồn. |
| `scripts/reserve_missing_seats_20261212.py` | Dự trữ nhóm liên quan tin thiếu số chỗ theo chính sách của đợt. |
| `scripts/compare_tree_depths_20261212.py`, `compare_tree_odd_depths_20261212.py`, `compare_tree_14_16_17_18_20261212.py` | So sánh các cấu hình độ sâu cây trên dữ liệu đã chỉ định. |
| `scripts/compare_tree_step1_20261212.py`, `compare_tree_step1_31_45_20261212.py`, `compare_tree_step1_46_60_20261212.py` | Các đợt quét tiếp độ sâu cây, bước 1. |
| `scripts/run_linear_20261212.py`, `tune_linear_20261212.py`, `tune_linear_more_20261212.py`, `tune_linear_12000_20261212.py`, `tune_linear_rates_20261212.py` | Chạy và điều chỉnh các cấu hình Linear Regression thực nghiệm. |
| `scripts/evaluate_current_validation_20261212.py` | Đánh giá các cấu hình đã chỉ định trên Validation của đợt đó. |
| `scripts/visual_prediction_examples_20261211.py` | Tạo ví dụ dự đoán trực quan với nhiều xe. |
| `scripts/report_all_samples.py`, `report_holdout.py` | Tạo báo cáo phân tích từ dự đoán/tập tương ứng; cần xem lịch sử sử dụng dữ liệu trước khi diễn giải. |
| `scripts/export_colab_demo.py`, `export_team_colab.py`, `export_visual_colab.py`, `colab_workspace.py`, `restore_demo_model.py` | Xây, hỗ trợ và khôi phục môi trường/demo notebook Colab. |
| `scripts/export_progress_datasets.py` | Xuất bộ dữ liệu phục vụ báo cáo tiến độ. |
| `tools/inspect_sources.py` | Tiện ích kiểm tra nguồn. |

## 8. Dữ liệu, kết quả, notebook và kiểm thử

| Nơi lưu | Ý nghĩa |
|---|---|
| `data/raw/`, `data/processed/` | Dữ liệu/snapshot nguồn và CSV crawler đã xử lý; không phải mặc định đều là dữ liệu ML cuối cùng. |
| `data/ml/<dataset_id>/` | Dataset ML theo phiên bản, quan sát, lý do loại và manifest tương ứng. |
| `data/splits/`, `data/partitions/` | Định nghĩa chia nhóm và các CSV Train/Validation/Test đã xuất. |
| `data/imports/`, `data/enrichments/`, `data/references/`, `data/derived/` | Dữ liệu nhập, bằng chứng, bổ sung và các bản dẫn xuất tùy đợt. |
| `data/checkpoints/`, `data/logs/`, `data/audits/`, `data/reviews/` | Trạng thái crawler, log, audit và rà soát. |
| `data/holdouts/`, `data/reserved_tests/` | Chính sách/tập giữ lại và dữ liệu dự trữ, cần xem manifest cụ thể. |
| `experiments/<run_id>/` | Manifest, chia tập, metric và kết quả của run; không phải toàn bộ là model. |
| `saved_models/<run_id>/` | Bundle chứa model và tiền xử lý được lưu cho run. |
| `reports/` | Kết quả phân tích, tuning, biểu đồ và báo cáo các đợt. |
| `examples/` | JSON mẫu để dự đoán, cấu hình hoặc tham chiếu; không phải tập huấn luyện. |
| `notebooks/` | Notebook Colab được tạo theo từng bản mã. Notebook nhóm trên Drive có thể là bản chụp cũ và không tự đồng bộ mọi thay đổi local. |
| `tests/` | Mã kiểm thử crawler, dữ liệu, model, CV, refit và artifact; `tests/fixtures/` chứa trang mẫu phục vụ kiểm thử. |
| `requirements*.txt` | Danh sách/phiên bản thư viện cho môi trường tương ứng. |
| `README.md`, `docs/` | Hướng dẫn, tài liệu và báo cáo; một số báo cáo mô tả trạng thái lịch sử. |

## 9. Trình tự đọc mã được khuyến nghị

1. Đọc `examples/predict_car.json`, rồi `car_price_ml/main.py` và `prediction.py` để hiểu đầu vào/đầu ra.
2. Đọc `data.py` → `splitting.py` → `preprocessing.py` để hiểu một dòng xe được lọc và biến thành số thế nào.
3. Đọc `models/baseline/model.py` → `models/linear/model.py` → `models/tree/model.py` → `models/knn/model.py` → `training.py` → `evaluation.py`.
4. Đọc `car_crawler/main.py` → `core/engine.py` → spider → parser → pipeline để hiểu dữ liệu được thu thập ra sao.
5. Cuối cùng đọc CV, refit, holdout và ledger để hiểu quản lý thí nghiệm, tránh nhầm Validation/Test.
