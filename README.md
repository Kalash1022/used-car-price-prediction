# Used Car Price Prediction

Dự án dự đoán **giá rao bán xe đã qua sử dụng, 4–9 chỗ** tại Việt Nam: thu thập dữ liệu → kiểm tra chất lượng → tiền xử lý → huấn luyện → đánh giá → dự đoán.

**Thuật toán ML cốt lõi tự cài bằng Python và NumPy**, gồm hai baseline trung vị, Linear Regression bằng Batch Gradient Descent, Decision Tree, Random Forest và KNN hồi quy tùy chọn. Không dùng Scikit-learn, TensorFlow, PyTorch, XGBoost, LightGBM hoặc CatBoost để thay thế thuật toán. Matplotlib dùng vẽ biểu đồ; Requests và Beautiful Soup dùng cho crawler.

Crawler tự xây dựng, không dùng Scrapy; có spider Bonbanh, Chợ Tốt Xe và JSON-LD mẫu. Tuổi xe được tính theo thời điểm quan sát/định giá, múi giờ UTC+7.

## 1. Chạy trên Google Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kalash1022/used-car-price-prediction/blob/forest-tree-optimization-20261213/notebooks/Car_Crawler_Visual.ipynb)

Notebook chính: [Car_Crawler_Visual.ipynb](notebooks/Car_Crawler_Visual.ipynb). Mã Python được mở thành từng ô để đọc/sửa, chia theo chương: thuật toán, pipeline ML, spider, engine và demo. Model cùng metadata đã được nhúng sẵn.

1. Mở notebook, chọn runtime Python 3/CPU.
2. Chọn **Runtime → Run all**: cài thư viện, ghi source, dự đoán mẫu, crawl tối đa **25 URL**, delay **2 giây**, rồi tạo báo cáo chất lượng.
3. Để chỉ dự đoán: chạy phần A, các ô source B–G, rồi ô nhập xe và dự đoán ở H; bỏ qua ô spider.
4. Để sửa thuật toán: sửa ô source → chạy lại ô đó → chạy ô demo tương ứng. Sửa hàm fit cần huấn luyện lại mới thay đổi model.

Repo hiện riêng tư: thành viên cần quyền truy cập GitHub. Chủ sở hữu cũng có thể tải notebook, mở bằng **Colab → File → Upload notebook**, lưu Drive và Share cho nhóm. Người nhận bản Drive không phải tải source/model riêng. Kết quả trong runtime cần lưu riêng trước khi VM bị xóa.

Notebook có đầy đủ source huấn luyện/đánh giá; các ô demo hiện chạy **predict, crawl và quality**, chưa tự huấn luyện. Không kèm dataset/split/Test lịch sử. Xem [hướng dẫn Colab](docs/COLAB.md).

## 2. Cài đặt trên máy

Yêu cầu **Git và Python 3.11+**; khuyến nghị Python 3.11. Chạy trong terminal tại thư mục dự án. Repo riêng tư cần đăng nhập GitHub với tài khoản được cấp quyền.

### Windows PowerShell

```powershell
git clone --branch forest-tree-optimization-20261213 https://github.com/Kalash1022/used-car-price-prediction.git
cd used-car-price-prediction
python -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install --upgrade pip
& '.\.venv\Scripts\python.exe' -m pip install -r requirements-ml.txt
```

Không cần activate môi trường; các lệnh bên dưới gọi trực tiếp Python của `.venv`. Nếu chỉ dùng crawler, cài `requirements.txt` thay cho `requirements-ml.txt`.

### Linux / macOS

```bash
git clone --branch forest-tree-optimization-20261213 https://github.com/Kalash1022/used-car-price-prediction.git
cd used-car-price-prediction
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-ml.txt
```

Với các lệnh PowerShell bên dưới, trên Linux/macOS thay `& '.\.venv\Scripts\python.exe'` bằng `python` sau khi activate.

`requirements-ml.lock.txt` ghi phiên bản của môi trường thực nghiệm; hướng dẫn cài mới dùng các khoảng phiên bản trong `requirements-ml.txt`.

## 3. Dự đoán ngay bằng model mẫu

Thư mục `saved_models/` và `experiments/` không được commit. **Sau khi clone, chạy lệnh khôi phục** để lấy model cùng metadata từ notebook đã có trong repo; không cần tải model riêng hoặc chạy notebook:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.restore_demo_model
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id refit_20261112T014726_ec981a7e --input examples/predict_car.json
```

Lệnh khôi phục chỉ đọc dữ liệu nhúng và kiểm tra hash, không thực thi code notebook. Model mẫu là **Decision Tree**, fit trên 436 mẫu development sau khi chọn cấu hình bằng grouped CV.

Sửa [examples/predict_car.json](examples/predict_car.json) để thử xe khác:

```json
{
  "condition": "used",
  "brand": "Toyota",
  "model": "Vios",
  "trim": "1.5 G",
  "year": 2019,
  "mileage": 60000,
  "fuel": "gasoline",
  "transmission": "automatic",
  "body_type": "sedan",
  "engine_capacity_l": 1.5,
  "seats": 5,
  "origin": "domestic",
  "location": "Hà Nội",
  "seller_type": "individual",
  "valuation_time": "2026-11-12T00:00:00+07:00"
}
```

JSON không hỗ trợ chú thích `//` và không có dấu phẩy sau trường cuối. Kilomet tính bằng km; thiếu kilomet dùng `null`, khác với `0`. Xe điện dùng `"fuel": "electric"`, `"engine_capacity_l": null`. Thời điểm định giá có múi giờ; nếu bỏ trường này, dùng thời điểm yêu cầu hiện tại UTC+7.

### Xử lý kilomet thiếu

Pipeline `Preprocessor` tính trung vị kilomet từ dữ liệu fit, thay giá trị thiếu khi biến đổi và tạo thêm đặc trưng `mileage_missing`. Giá trị trung vị cùng tham số biến đổi được lưu trong model; khi dự đoán nhập `"mileage": null` để dùng lại chúng. Các mô hình dùng ma trận đặc trưng (Linear Regression, Decision Tree và KNN) dùng kilomet; hai baseline trung vị giá không dùng kilomet. Trong cross-validation, mỗi fold fit trung vị từ phần Train của fold. Khi refit trên Train + Validation sau khi chọn cấu hình, trung vị được tính lại từ phần refit.

Để xem kết quả với phân chia đã lưu của dataset `used-cars-v1-d35c47b5b4f3a7ac`, chạy tại thư mục dự án:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.export_mileage_median_20261211
```

Kết quả nằm trong `data/derived/used-cars-v1-d35c47b5b4f3a7ac-mileage-median/`. Hai CSV chỉ là bảng đối chiếu: `mileage` là dữ liệu gốc, `mileage_for_model` là giá trị hiển thị sau điền và `mileage_missing` ghi nhận thiếu ban đầu. Không dùng hai bảng này làm đầu vào huấn luyện: pipeline cần tự fit trên đúng tập Train của lần chạy. Dataset phải tồn tại trong `data/ml/`. Lệnh không ghi đè kết quả đã tồn tại; có thể chọn thư mục khác bằng `--output`.

### Tập Test hồi cứu và quy tắc model mới

Split `group-3a65f6f44dbb8282` của dataset `used-cars-v1-d35c47b5b4f3a7ac` có 32.564 Train, 4.496 Validation và 2.371 Test. Các tệp xuất nằm ở `data/partitions/group-3a65f6f44dbb8282-retrospective-v3/`, với `partition` là tập mới và `prior_partition` là tập trước khi chia; khi huấn luyện dùng `--dataset-id used-cars-v1-d35c47b5b4f3a7ac --split-id group-3a65f6f44dbb8282`. Đây là Test hồi cứu từ dữ liệu đã tham gia phát triển, chỉ cho kết quả tham khảo; đánh giá cuối cần Test độc lập mới. Các cặp nghi trùng được xếp cùng tập nhưng không loại trừ mọi tin đăng lại. Việc huấn luyện vẫn phải vượt kiểm tra `--usage-id` và bảo vệ các Test lịch sử.

Model huấn luyện mới lưu chính sách làm sạch và bảng tham chiếu trong preprocessing. Các quy tắc được áp dụng cho Train, Validation, Test, các fold CV, refit và dự đoán. Chỉ suy luận dung tích khi thiếu, cấu hình khớp đủ điều kiện và `title` xác nhận dòng xe, phiên bản, năm; bỏ trống nếu không chắc. Giá trị suy luận không phải xác minh xe bằng VIN. Model cũ không có chính sách này tiếp tục dùng cách xử lý cũ. Notebook Colab chứa bản mã nhúng riêng và cần cập nhật trước khi dùng thay đổi này trên Colab.

Với input trên, model mẫu trả khoảng **377.571.429 VND**, tuổi xe **7**, kèm các danh mục chưa gặp khi fit. Đây là **giá rao bán ước tính**, không phải giá giao dịch được xác nhận.

Muốn lưu artifact ở nơi khác:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.restore_demo_model --output-dir demo_artifacts
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --output-dir demo_artifacts --run-id refit_20261112T014726_ec981a7e --input examples/predict_car.json
```

## 4. Thu thập dữ liệu

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --source bonbanh --max-pages 100 --delay 2
& '.\.venv\Scripts\python.exe' -m car_crawler runs
```

Mỗi lượt tối đa **100 URL**, delay ít nhất **2 giây**. `--max-pages` là số URL xử lý, gồm cả URL lỗi/bị từ chối; không phải số tin xe thu được. Có thể đổi nguồn thành `chotot`; website có thể từ chối truy cập hoặc thay đổi cấu trúc.

Tiếp tục một snapshot đang dở bằng ID lệnh trước đã in:

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --resume SNAPSHOT_ID --max-pages 100 --delay 2
```

`Ctrl+C` lưu checkpoint và xuất CSV. Snapshot `paused` còn queue; `complete` đã hết queue; `completed_with_errors` còn URL lỗi. Với `blocked` hoặc `unavailable`, xem log và tình trạng nguồn trước khi tiếp tục. Giữ robots.txt, rate limit, retry và cơ chế dừng khi 401/403, 429 kéo dài hoặc challenge. Không vượt kiểm soát truy cập.

Thêm `--retry-failed` khi chủ động thử lại URL failed. URL bị robots từ chối không tự đưa lại vào queue. Chỉ một tiến trình ghi trên một thư mục dữ liệu; dùng `--data-dir` riêng cho công việc độc lập.

Raw giữ giá trị nguồn, HTML/JSON phản hồi và lý do loại. Processed có schema mở rộng `condition`, `seats`, `engine_capacity_l`, `trim`. Giá dùng VND; kilomet chưa biết để thiếu. Crawler không tải ảnh và không render JavaScript.

## 5. Chuẩn bị dữ liệu, huấn luyện và đánh giá

Sau khi lượt crawl kết thúc:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml prepare-data
& '.\.venv\Scripts\python.exe' -m car_price_ml quality --dataset-id DATASET_ID
```

Thay `DATASET_ID` bằng ID `used-cars-v1-...` được in từ `prepare-data`. Chỉ nhận xe cũ 4–9 chỗ; xuất cả các dòng bị loại/lý do, thống kê thiếu, trùng và độ phủ. Dataset có phiên bản, snapshot nguồn và hash để truy vết.

Với **dataset mới của một thực nghiệm độc lập**, chưa có Test lịch sử cần bảo vệ:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml split --dataset-id DATASET_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml train --dataset-id DATASET_ID
```

- Chia theo nhóm tin: **70% Train / 15% Validation / 15% Test**, seed **42**. Nhóm không chồng giữa các tập.
- Median/scaler/one-hot chỉ học từ Train. Baseline nhóm cần tối thiểu 20 mẫu, fallback hãng rồi toàn Train.
- Mặc định huấn luyện hai baseline, Linear Regression không Ridge, Ridge Regression và Decision Tree; chọn model bằng MAE trên Validation, không tự chấm Test trong lệnh train. Hệ số Ridge mặc định 0,01, đổi bằng `--ridge` với giá trị dương.
- Mặc định cần ít nhất 500 mẫu. Để thử kỹ thuật với dữ liệu nhỏ hơn, thêm `--allow-small-data`; báo cáo ghi rõ giới hạn này.

Nếu workspace đã có lịch sử Test, làm theo [ML_REVIEW.md](docs/ML_REVIEW.md): dựng usage ledger, rà soát nhóm, tạo development không chứa nhóm được bảo vệ và truyền `--usage-id` cho train. Không trộn dữ liệu rồi chia lại để gọi Test cũ là Test mới.

Trong run mới, `--model linear_regression` chọn hồi quy không Ridge; `--model ridge_regression` chọn mô hình Ridge. Cả hai dùng bộ giải NumPy chung, học hệ số riêng và có điểm Validation riêng. Các run cũ dùng tên `linear_regression` cho cả hai trường hợp: xem `params.ridge` trong bundle hoặc trường `ridge` khi dự đoán để biết chính xác.

### Thêm KNN vào một lượt huấn luyện

Với dataset development đủ điều kiện theo quy tắc trên, thêm `--include-knn --knn-neighbors 5` vào lệnh `train`. KNN tìm 5 mẫu Train gần nhất theo khoảng cách Euclid trên đặc trưng đã tiền xử lý, rồi lấy trung bình giá. Dùng `--model knn` khi dự đoán từ **run có lưu KNN**. File mẫu `examples/cv_knn.json` cho phép chỉ định các cấu hình KNN trong lệnh `cross-validate --config examples/cv_knn.json`.

KNN lưu ma trận đặc trưng và nhãn Train trong bundle; file model có thể lớn và tính khoảng cách trên tập lớn có thể chậm. Điểm KNN trên Train có thể bao gồm chính mẫu đang xét làm hàng xóm, vì vậy cần dùng Validation để so sánh. Có thể chọn `--knn-weights distance` hoặc `distance_squared` cho trọng số theo khoảng cách; mặc định là `uniform`. Run cũ không tự có KNN; xem thêm [ML_TRAINING.md](docs/ML_TRAINING.md).

### Cây quyết định và rừng ngẫu nhiên

Thêm `--include-forest` vào lệnh `train` để huấn luyện Random Forest cùng các mô hình mặc định. Điều chỉnh rừng bằng `--forest-n-estimators`, `--forest-max-depth`, `--forest-min-samples-leaf`, `--forest-min-samples-split`, `--forest-max-features`, `--forest-min-impurity-decrease`. Các tùy chọn tương ứng của cây gồm `--tree-max-depth`, `--tree-min-samples-leaf`, `--tree-min-samples-split`, `--tree-max-features`, `--tree-min-impurity-decrease`. Dự đoán từ run có forest bằng `--model random_forest`; ví dụ cấu hình CV ở `examples/cv_trees.json`. Bộ dữ liệu hiện tại cần vượt kiểm tra usage ledger và Test dự phòng; xem [ML_TRAINING.md](docs/ML_TRAINING.md). Các lượt huấn luyện và đánh giá Validation gần đây được tổng hợp trong [báo cáo](reports/optimization_100_20261213.md).

Lệnh train in `RUN_ID`. Đánh giá mặc định trên Validation, dự đoán bằng model vừa huấn luyện:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml evaluate --run-id RUN_ID
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id RUN_ID --input examples/predict_car.json
```

Sau khi chốt cấu hình, chủ động chọn `--partition test` cho đánh giá cuối. **MAE** là chỉ số chính, kèm RMSE và R². Model, preprocessing, cấu hình, split và hash được lưu để tải lại.

### Xuất Train / Validation / Test thành CSV

Khi dataset và artifact của run còn trên máy:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.export_split_csv --split experiments/RUN_ID/splits.json
```

Xuất `train.csv`, `validation.csv`, `test.csv` và `export_manifest.json` vào `data/splits/<split_id>/`. Giữ đúng danh sách ID đã chia; không chia lại. CSV UTF-8 BOM mở được tiếng Việt trong Excel.

Model refit mẫu chỉ kèm metadata cần cho inference. Nhánh này có snapshot dữ liệu trong `data/`; `experiments/`, `saved_models/` và các artifact thực nghiệm lớn trong `reports/` vẫn cần được chuẩn bị riêng để khôi phục những run tương ứng.

## 6. Cấu trúc dự án

```text
car_crawler/                 # Engine, scheduler, downloader, spider, parser, pipeline
car_price_ml/                # Dataset, quality, preprocessing, split/CV, train/evaluate/predict
  models/                    # Baseline, Linear GD, CART tự cài
examples/                    # Input dự đoán và cấu hình CV mẫu
notebooks/                   # Notebook chia sẻ, có source/model nhúng
scripts/                     # Khôi phục demo, xuất Colab/CSV và báo cáo
tests/                       # Kiểm thử crawler và ML; fixture tổng hợp
docs/                        # Hướng dẫn, thực nghiệm và điểm tiếp tục
data/                        # Snapshot dữ liệu được chia sẻ trên nhánh này
  checkpoints/crawler.sqlite3
  raw/                       # CSV nguồn và responses HTML/JSON
  processed/                 # CSV crawler chuẩn hóa
  ml/<dataset_id>/            # observations/excluded/quality/manifest/inputs
  splits/                    # Danh sách ID và các CSV xuất theo split
  holdouts/                  # Test độc lập đóng băng theo policy
experiments/<run_id>/        # Config, split, metrics, dự đoán, biểu đồ, hash
saved_models/<run_id>/       # bundle.json: model và preprocessing
```

`.venv/`, model và lịch sử thực nghiệm được gitignore. Các tệp `data/` đã có trên nhánh được theo dõi; dữ liệu mới trong `data/` vẫn bị gitignore và cần được chủ động thêm. Snapshot `data/` chiếm khoảng 3 GiB sau checkout; bao gồm cả Test dự trữ, cần giữ riêng khỏi quá trình chọn mô hình. Notebook mang theo một snapshot source/model phục vụ demo; cần export lại khi source/model thay đổi:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.export_visual_colab --run-id refit_20261112T014726_ec981a7e
```

## 7. Kết quả và phạm vi hiện tại

- Thực nghiệm ban đầu: **513 mẫu**, Train **359**, Validation **77**, Test **77**.
- Grouped CV 5 phần trên **436 mẫu development**; model refit là Decision Tree depth 8, leaf tối thiểu 2.
- Test độc lập mới **100 nhóm tin**: MAE **268,265 triệu VND**, RMSE **455,345 triệu VND**, R² **0,7794**.
- **Cả Test 77 và Test 100 đều đã được xem.** Phát triển tiếp cần một Test độc lập mới cho kết luận mới.

Độ phủ nghiêng Hà Nội/TP.HCM, nhóm xe hiếm còn ít mẫu; có kilomet cần xác minh và hai cặp tin nghi cùng xe chưa được xác nhận. Chia nhóm hiện theo source/listing ID nên chưa bảo đảm phát hiện mọi xe đăng lại dưới ID khác. Chưa có đánh giá theo thời gian dài hoặc API/UI.

### Đợt bổ sung Chợ Tốt ngày 23/11/2026 — artifact trên máy hiện tại

- Sao chép 575 quan sát Chợ Tốt từ `D:\DATA`, tương ứng 343 tin riêng biệt, trong đó 305 tin xe cũ; đối chiếu hash 1237 file. Giữ nguyên dữ liệu nguồn.
- Sửa cách đọc nhãn số chỗ `carseats`. Bổ sung 23 tin còn thiếu: 6 từ mô tả gốc, 17 theo thông số hãng/nhà phân phối có URL; 28 tin chưa rõ cấu hình giữ thiếu. Không giải mã enum số thành số chỗ. Tham chiếu theo dòng xe chưa thay thế xác minh đăng ký/VIN.
- Dataset chuẩn mới: 991 tin đạt phạm vi (719 Bonbanh + 272 Chợ Tốt). Sau khi giữ riêng 177 Test lịch sử và 84 tin cần rà soát, còn 730 tin: **Train 511 / Validation 109 / Test 110**. Test mới chỉ gồm Chợ Tốt chưa chấm; đây là holdout nguồn offline.
- Run lịch sử `20261123T135027_24cfd1c2`: từng chọn **Random Forest** bằng MAE Validation 415,38 triệu VND; Test MAE 285,86 triệu, RMSE 480,67 triệu, R² 0,2344. Forest đã được khôi phục trong pipeline; chưa kiểm tra lại khả năng tải run lịch sử. Không so trực tiếp với Test 100 cũ để kết luận cải thiện.
- CSV theo mục đích tại `data/partitions/group-35b06d21daeb4ade/`: `train.csv`, `validation.csv`, `test.csv`, `historical_evaluation.csv`, `quarantine.csv`, `excluded.csv`, kèm manifest/hash. Báo cáo và biểu đồ cục bộ tại `reports/chotot_20261123/`. Có CSV riêng 23 tin đã bổ sung và 28 tin cần tra tiếp.

Các bước nhập/bổ sung/tạo dữ liệu cho snapshot hiện tại:

```powershell
cd D:\ML\car-crawler
& '.\.venv\Scripts\python.exe' -m scripts.import_chotot_data --source-dir D:\DATA\data
& '.\.venv\Scripts\python.exe' -m scripts.inventory_chotot_evidence
& '.\.venv\Scripts\python.exe' -m scripts.build_chotot_supplements
& '.\.venv\Scripts\python.exe' -m car_price_ml prepare-data
& '.\.venv\Scripts\python.exe' -m scripts.prepare_chotot_training
```

Quy tắc tham chiếu trong `examples/chotot_seat_references_20261123.json`; cấu hình fit trong `examples/train_chotot_20261123.json`. Các script của đợt này từ chối thay đổi inventory/supplement/split đã đóng băng; dữ liệu mới cần phiên bản mới. Các ID trên phụ thuộc snapshot và phiên bản mã nguồn.

Dự đoán bằng model mới, hoặc mở lại báo cáo từ kết quả Test đã lưu:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261123T135027_24cfd1c2 --input examples/predict_car.json
& '.\.venv\Scripts\python.exe' -m scripts.report_chotot_training
```

Lệnh report không chấm lại Test. Model/dataset cục bộ này chưa được nhúng vào notebook hay đưa lên GitHub. Ledger `usage-894f374f455145fc` được lập trước run ngày 11/12/2026 và đã cũ; cần tạo ledger mới trước lượt phát triển tiếp.

### Dataset DATA ngày 11/12/2026 — artifact trên máy hiện tại

- Nguồn `D:\DATA\data\datasets\used-cars-v1-cefc90b244c173b6\observations.csv`: 48.664 tin đã lọc. Bản dẫn xuất `used-cars-v1-dec485021d010071` có 47.965 tin; 699 tin được giữ riêng do thuộc Test cũ hoặc nghi trùng với Test cũ.
- Split `group-a8b86ddc17b8a764`: Train 33.762 / Validation 7.233 / Test 6.970, seed 42. Tập được gom theo nhóm tin và ứng viên trùng; đây không phải Test theo thời gian. CSV nằm trong `data/partitions/group-a8b86ddc17b8a764/` trên máy đã chuẩn bị dữ liệu.
- Run `20261211T092604_3c86b8ba` chọn Decision Tree theo MAE Validation 266,39 triệu VND. Test 6.970 mẫu đã chấm một lần: MAE 263,32 triệu, RMSE 554,36 triệu, R² 0,7292. Đây là cấu hình thử; Linear chưa hội tụ sau 500 vòng. Không so trực tiếp với kết quả trên các tập Test khác; Test này đã xem và cần giữ ngoài các lượt phát triển tiếp.
- Script `scripts/prepare_data_20261211.py` dành cho snapshot và lịch sử dữ liệu cụ thể trên máy này; cần file nguồn, ledger cũ và các dataset local mà script tham chiếu. Clone repo không mang theo các tệp đó, các tập CSV hay model đã fit. Notebook Colab chia sẻ trước đây chưa được cập nhật theo run này.
- Chưa hoàn thành tạo ledger sau run mới; trước lượt phát triển tiếp cần chạy `python -m car_price_ml build-usage`, xác nhận Test mới được bảo vệ, và không sử dụng ledger cũ để fit tiếp.

### Development đã xử lý sau rà soát — 11/12/2026

Dataset cục bộ `used-cars-v1-e2136ec181400003` được dẫn xuất từ Train/Validation
của split trên: Train **32.564**, Validation **6.867**, cách ly **1.564** tin
có cờ mâu thuẫn hoặc nghi trùng. Các cặp nghi trùng chưa được xác nhận cùng xe.
Dataset này không chứa Test; các tập cũ và nguồn D:\DATA được giữ nguyên.

Thư mục `data/ml/used-cars-v1-e2136ec181400003/` có `train.csv`,
`validation.csv`, `quarantine.csv`, `changes.csv`, manifest/hash và bản nguồn
đóng băng. `car_price_ml/cleaning_rules_20261211.py` chứa quy tắc chuẩn hóa;
phải dùng cùng quy tắc khi phát triển model và xử lý đầu vào dự đoán sau này.
Chưa có model được fit trên phiên bản này; cần hoàn thành usage ledger, bảo vệ
các nhóm Test đã xem, và tạo Test mới trước khi đưa ra đánh giá độc lập.

### Bổ sung dung tích bằng tài liệu xe — 11/12/2026

Dataset local `used-cars-v1-d35c47b5b4f3a7ac` dẫn xuất từ bộ development đã
xử lý, bổ sung dung tích động cơ cho 25 tin có thông tin hãng, năm, phiên bản,
nhiên liệu, hộp số và xuất xứ khớp quy tắc tại
`examples/engine_reference_rules_20261211.json`. Dung tích là **suy luận theo
tài liệu công bố**, chưa được xác nhận bằng VIN/đăng kiểm từng xe; các tin
không đủ căn cứ vẫn giữ thiếu. Tệp `engine_enrichments.csv` và thư mục `inputs/`
trong dataset lưu ID tin, URL, hash và bản chụp nguồn. Không dùng giá hoặc
kilomet từ tài liệu tham khảo.

Bộ này vẫn chỉ gồm Train/Validation lịch sử; chưa fit model hoặc đánh giá Test
mới. Cần hoàn thành usage ledger trước khi phát triển tiếp và bảo đảm cách
xử lý suy luận thông số được áp dụng nhất quán cho xe dự đoán sau này.

## 8. Tài liệu và kiểm thử

| Tài liệu | Nội dung |
| --- | --- |
| [ML_DATA](docs/ML_DATA.md) | Schema, lọc và chất lượng dữ liệu |
| [ML_TRAINING](docs/ML_TRAINING.md) | Thuật toán, tiền xử lý, train/evaluate/predict |
| [ML_CV](docs/ML_CV.md) | Grouped cross-validation |
| [ML_REFIT](docs/ML_REFIT.md) | Refit và chính sách Test mới |
| [ML_REVIEW](docs/ML_REVIEW.md) | Ledger, rà soát tin, bảo vệ Test |
| [COLAB](docs/COLAB.md) | Notebook và cách chia sẻ |
| [EXPERIMENT_001](docs/EXPERIMENT_001.md) → [004](docs/EXPERIMENT_004.md) | Các đợt thực nghiệm và giới hạn |
| [PROJECT_STATE](docs/PROJECT_STATE.md) | Điểm tiếp tục, việc đã làm/kiểm tra/còn mở |

Chủ động chạy kiểm thử khi cần:

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
& '.\.venv\Scripts\python.exe' -m pip check
```

Mốc đã ghi nhận: **107 kiểm thử thành công** trong đợt 004; không đồng nghĩa đã chạy lại suite trong mỗi lần cập nhật tài liệu. Kiểm thử dùng fixture tổng hợp và localhost, không tự crawl web thật.

Tra cứu các lệnh:

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler --help
& '.\.venv\Scripts\python.exe' -m car_price_ml --help
```
