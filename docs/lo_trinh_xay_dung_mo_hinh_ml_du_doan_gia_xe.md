# Lộ trình xây dựng mô hình ML dự đoán giá rao bán xe ô tô đã qua sử dụng tại Việt Nam

Cập nhật: 12/11/2026. Bản lộ trình được điều chỉnh sau khi đối chiếu mã nguồn `car_crawler` và snapshot Bonbanh ngày 10/11/2026.

## 1. Mục tiêu và phạm vi

Xây dựng hệ thống dự đoán **giá rao bán tại thời điểm quan sát** của xe ô tô **đã qua sử dụng** tại Việt Nam, dựa trên đặc điểm xe và thông tin có thể biết khi dự đoán.

- Tự cài đặt thuật toán ML cốt lõi bằng Python và NumPy.
- Không dùng Scikit-learn, TensorFlow, PyTorch, XGBoost, LightGBM hoặc CatBoost để thay thế thuật toán cốt lõi.
- Xây dựng quy trình thu thập, kiểm tra dữ liệu, chia tập, tiền xử lý, huấn luyện, đánh giá và dự đoán có thể tái lập.
- Giá đích là giá người bán ghi trên tin đăng; kết quả không được diễn giải thành giá giao dịch thực tế.

### Phạm vi dữ liệu

- Tập dùng cho ML chỉ nhận bản ghi được xác định là `condition=used` từ thông tin nguồn có bằng chứng.
- Phạm vi thực nghiệm đầu tiên đã chốt: xe đã qua sử dụng 4–9 chỗ; xe khách 29 chỗ nằm ngoài phạm vi.
- Xe mới được lưu ở dữ liệu gốc và ghi lý do loại khỏi tập ML.
- Tình trạng chưa xác định được giữ là thiếu và đưa vào danh sách cần kiểm tra; không suy ra xe cũ chỉ từ năm sản xuất hoặc kilomet.
- Mỗi thực nghiệm công bố nhóm loại xe và số chỗ thuộc phạm vi đánh giá. Khi thực nghiệm trên xe con, tách xe khách như mẫu Fuso Rosa 29 chỗ khỏi tập xe con và ghi lại quy tắc lọc.
- Chưa cam kết khả năng dự đoán cho toàn bộ hãng, dòng xe, khu vực hoặc loại xe khi chưa có dữ liệu đánh giá tương ứng.

## 2. Quy trình tổng thể

```text
Crawler
  -> Raw Dataset + HTML/JSON gốc + thông tin snapshot
  -> Kiểm tra schema, đơn vị và chất lượng trích xuất
  -> Chuẩn hóa theo quy tắc cố định, lọc phạm vi xe đã qua sử dụng
  -> Nhận diện bản ghi/tin/xe trùng và tạo mã nhóm
  -> Đóng phiên bản dataset, chia Train / Validation / Test
  -> EDA phục vụ xây dựng mô hình trên Train
  -> Fit imputer / encoder / scaler và quy tắc học từ dữ liệu trên Train
  -> Transform Validation và Test bằng bộ tiền xử lý đã fit
  -> Baseline -> Linear Regression -> Decision Tree -> Random Forest
  -> Chọn mô hình bằng Validation hoặc Cross Validation
  -> Đánh giá cuối cùng trên Test
  -> Lưu toàn bộ pipeline -> Hàm dự đoán / API / Demo
```

Phân biệt các thao tác cố định, như đổi đơn vị hoặc ánh xạ nhãn theo tài liệu nguồn, với các thao tác học tham số, như điền median, gộp category hiếm hoặc đặt ngưỡng outlier từ phân bố. Các thao tác học tham số phải được fit sau khi chia tập và chỉ trên phần train tương ứng.

Trong Cross Validation, fit lại toàn bộ tiền xử lý trong từng fold. Có thể kiểm tra schema, tình trạng thiếu và tính toàn vẹn trên toàn bộ dữ liệu để kiểm toán; không dùng phân tích giá hoặc sai số trên Test để chọn feature, ngưỡng làm sạch hoặc hyperparameters. Tham khảo [nguyên tắc tránh data leakage](https://scikit-learn.org/stable/common_pitfalls.html).

## 3. Giai đoạn 1 - Hoàn thiện dữ liệu đầu vào

### 3.1. Trạng thái crawler

Các trạng thái dưới đây mô tả bằng chứng hiện có, không thay thế việc kiểm tra khi mở rộng thu thập.

| Thành phần | Trạng thái |
| --- | --- |
| Engine, scheduler, downloader, parser và pipeline riêng | Đã có trong mã nguồn |
| Spider Bonbanh, Chợ Tốt và JSON-LD mẫu | Đã có trong mã nguồn; lượt chạy trong phiên này mới xác nhận Bonbanh |
| Theo link phân trang và trang chi tiết | Đã cài đặt; cần xác nhận độ phủ khi chạy lớn |
| Timeout, retry, rate limit, robots.txt và dừng khi bị chặn | Đã cài đặt; tiếp tục theo dõi trên nguồn thực |
| Checkpoint/resume bằng SQLite, xuất raw/processed và lưu response | Đã cài đặt |
| Crawl Bonbanh có giới hạn | Đã chạy ngày 10/11/2026: xử lý 10 URL, lưu 9 tin |
| Lọc xe cũ 4–9 chỗ; chuẩn hóa tình trạng, số chỗ, dung tích và phiên bản | Đã triển khai schema v2 và `car_price_ml prepare-data`; chi tiết ở `docs/ML_DATA.md` |
| Báo cáo chất lượng dữ liệu có manifest/hash | Đã triển khai `car_price_ml quality` |
| Tiếp tục công việc sau khi hạn mức reset | Lưu `docs/PROJECT_STATE.md`; người dùng tiếp tục thủ công |
| Huấn luyện, đánh giá và dự đoán ML | Đã có hai baseline, Linear Regression, Tree/Forest, CV/refit/Test mới/predict CLI; thực nghiệm 003 fit 436 mẫu, đánh giá 100 nhóm mới, dataset hiện 647 mẫu; chất lượng/độ phủ/time split còn tiếp tục |

`--max-pages` hiện giới hạn số URL được xử lý trong mỗi lượt chạy của từng nguồn, gồm trang danh sách, trang chi tiết và URL lỗi; không phải số tin xe hoặc số trang danh sách.

### 3.2. Thuộc tính và định nghĩa

| Nhóm | Trường đề xuất | Quy tắc |
| --- | --- | --- |
| Định danh và truy vết | `source`, `listing_id`, `url`, `snapshot_id` | Dùng quản lý dữ liệu và chia tập; không đưa vào feature ban đầu |
| Thời điểm | `crawl_time`, `posted_at`, `first_seen_at` | `crawl_time` là thời điểm quan sát; `first_seen_at` được tính từ lịch sử thu thập hiện có |
| Đặc điểm xe | `brand`, `model`, `trim`, `year` | Giữ nhãn gốc và cách ánh xạ; phiên bản chưa rõ thì để thiếu |
| Giá và quãng đường | `price`, `mileage` | Giá nguyên VND; quãng đường km; giữ `price_raw`, `mileage_raw` |
| Tình trạng | `condition` | Nhãn chuẩn `used`, `new`; giá trị chưa biết để thiếu và lưu nhãn nguồn |
| Kỹ thuật | `fuel`, `transmission`, `body_type`, `engine_capacity_l`, `seats` | Dung tích tính bằng lít; số chỗ là số nguyên; xe điện có dung tích không áp dụng |
| Nguồn gốc và khu vực | `origin`, `location` | Chuẩn hóa tên theo ánh xạ có phiên bản |
| Tin đăng | `seller_type`, `title`, `image` | Chưa xác định loại người bán thì để thiếu; title/image phục vụ kiểm tra trong bản đầu |
| Thông tin bổ sung | Tai nạn, bảo dưỡng, đăng kiểm nếu nguồn cung cấp | Giữ nguồn bằng chứng; thiếu thông tin không đồng nghĩa không có sự kiện |

`crawl_time` được lưu với múi giờ rõ ràng. Khi tính năm quan sát, chuyển sang UTC+7 cho thống nhất với bối cảnh Việt Nam. `first_seen_at` là lần đầu hệ thống nhìn thấy tin, không khẳng định là ngày xe được đăng bán lần đầu.

Raw Bonbanh giữ tình trạng, số chỗ và chuỗi động cơ trong `attributes_raw`. Schema v2 đã trích xuất các trường này và phiên bản từ thông tin đủ rõ. `seller_type` nhận diện salon khi có bằng chứng liên kết nguồn; trường hợp chưa rõ giữ thiếu.

### 3.3. Bản ghi, tin đăng và xe

- Một lần quan sát được nhận diện bởi `(snapshot_id, source, listing_id)`.
- Các lần quan sát cùng `(source, listing_id)` thuộc cùng nhóm tin.
- Cùng một xe có thể có nhiều ID hoặc xuất hiện ở nhiều nguồn. Chỉ gộp thành nhóm xe khi có bằng chứng đủ tin cậy; lưu căn cứ và mức độ chắc chắn.
- Hãng, dòng xe và năm giống nhau chưa đủ xác nhận là cùng xe.
- Giữ lịch sử quan sát trong raw. Với thực nghiệm đầu, ưu tiên một quan sát cho mỗi nhóm tin/xe theo quy tắc cố định để hạn chế tin tồn tại lâu chi phối dataset.
- Nếu dùng nhiều quan sát của một nhóm, công bố quy tắc chọn mẫu/trọng số và giữ nhóm đó trong cùng một tập dữ liệu.

### 3.4. Chất lượng và quy mô

| Quy mô tham khảo | Mục đích | Bằng chứng cần kèm |
| --- | --- | --- |
| 100–300 tin xe cũ riêng biệt | Kiểm tra pipeline dữ liệu | Schema, quy tắc lọc, thống kê thiếu/trùng và kiểm tra mẫu đối chiếu nguồn |
| 500–1.000 tin xe cũ riêng biệt | Thử nghiệm baseline và Linear Regression | Báo cáo độ phủ, phiên bản dataset và split không chồng nhóm |
| 3.000–5.000 tin xe cũ riêng biệt | So sánh sơ bộ ba mô hình | Số mẫu từng nhóm, sai số theo nhóm và mức cải thiện so với baseline |
| 10.000+ tin xe cũ riêng biệt | Mở rộng thực nghiệm | Độ phủ nhóm mục tiêu và đánh giá theo thời gian khi có đủ lịch sử |

Các mốc này phục vụ lập kế hoạch; chất lượng đánh giá còn phụ thuộc độ đa dạng, tính độc lập và mức đại diện của dữ liệu. Báo cáo đồng thời số quan sát, số tin riêng biệt và số nhóm xe nhận diện được.

Mỗi phiên bản dataset phải có báo cáo: số dòng đầu vào/đầu ra, lý do loại, tỷ lệ thiếu từng trường, số trùng lặp, phân bố hãng–model–năm–khu vực–loại xe–số chỗ và nguồn/thời gian quan sát. Các giới hạn độ phủ phải được ghi rõ trước khi huấn luyện.

### 3.5. Mẫu đã kiểm tra ngày 10/11/2026

Snapshot `20261110_232123_763260_59e0ae` có 9 dòng, 18 cột trong CSV processed hiện tại:

- 7/9 tin Mercedes Benz; 8/9 ở TP. Hồ Chí Minh.
- `mileage` thiếu 1/9; `seller_type` thiếu 9/9.
- Raw xác định 8 tin xe đã dùng và 1 tin xe mới là Hyundai SantaFe. Tin xe mới phải được loại khi tạo tập ML xe cũ.
- Trong các tin xe đã dùng có Mitsubishi Fuso Rosa 29 chỗ. Nếu thực nghiệm xe con, cần loại thêm tin này theo phạm vi loại xe/số chỗ.
- Tin E class đời 2023 được nguồn ghi `25 Km`. Cần gắn cờ kiểm tra, giữ nguyên giá trị nguồn; chưa có căn cứ đổi thành 25.000 km.

Mẫu này dùng kiểm tra luồng dữ liệu. Một snapshot có quy mô này chưa đủ để đánh giá mô hình hoặc khả năng dự đoán trong tương lai.

## 4. Giai đoạn 2 - EDA và báo cáo chất lượng

### Kiểm toán dữ liệu

- [ ] Kiểm tra kiểu, đơn vị, schema và thời điểm quan sát.
- [ ] Thống kê số quan sát, số tin riêng biệt, số nhóm xe và tỷ lệ thiếu.
- [ ] Đối chiếu nhãn xe cũ/mới, số chỗ, giá và kilomet với response đã lưu trên mẫu kiểm tra.
- [ ] Kiểm tra phân trang có giúp mở rộng độ phủ thay vì chỉ lặp lại tin nổi bật.
- [ ] Ghi tỷ lệ lỗi parser, bản ghi bị loại và trường chưa trích xuất được.

### EDA phục vụ mô hình trên Train

- [ ] Thống kê min, max, mean, median, standard deviation và các phân vị của biến số.
- [ ] Phân tích số lượng và phân bố giá theo hãng, model, phiên bản, năm, tuổi xe và khu vực.
- [ ] Kiểm tra quan hệ giữa giá với kilomet, nhiên liệu, hộp số, dung tích và số chỗ.
- [ ] Đếm category hiếm, số category và mức thiếu dữ liệu theo từng nhóm.
- [ ] Kiểm tra các trường hợp bất thường bằng dữ liệu nguồn và lập quy tắc xử lý có lý do.

Biểu đồ: histogram giá, boxplot theo nhóm, scatter giá–kilomet/tuổi xe, bar chart độ phủ và heatmap tương quan biến số. Luôn kèm số mẫu khi phân tích nhóm nhỏ.

**Đầu ra:** báo cáo chất lượng, biểu đồ EDA trên Train, danh sách vấn đề cần sửa và giới hạn của dataset.

## 5. Giai đoạn 3 - Chia tập và tiền xử lý

### 5.1. Làm sạch theo quy tắc cố định

- Lọc đúng phạm vi `condition=used`; ghi riêng xe mới, tình trạng chưa rõ và loại xe ngoài phạm vi thực nghiệm.
- Chuẩn hóa VND, km, tên hãng/model/khu vực theo quy tắc có phiên bản.
- Kiểm tra định danh, nguồn, URL, thời điểm quan sát, giá dương, năm sản xuất và kilomet không âm khi có giá trị.
- Năm sản xuất không hợp lý so với thời điểm quan sát phải được gắn cờ và kiểm tra. Không tự kẹp tuổi xe âm thành 0; cần phân biệt năm sản xuất với năm phiên bản nếu nguồn sử dụng hai khái niệm khác nhau.
- Giữ riêng kilomet thiếu và kilomet bằng 0; không tự nhân kilomet lên 1.000 vì thấy giá trị thấp.
- Giá cao được kiểm tra trong bối cảnh hãng/model/phiên bản; không loại toàn bộ xe đắt chỉ bằng ngưỡng IQR trên dataset hỗn hợp.
- Lưu raw nguyên trạng; mọi sửa đổi có bằng chứng được ghi vào dữ liệu dẫn xuất và nhật ký xử lý.

### 5.2. Chia Train / Validation / Test

Có thể bắt đầu với tỷ lệ xấp xỉ 70% / 15% / 15%, điều chỉnh theo kích thước nhóm và phạm vi đánh giá.

- **Train:** học mô hình, bộ tiền xử lý và mọi thống kê dùng để dự đoán.
- **Validation:** chọn feature, quy tắc học từ dữ liệu và hyperparameters.
- **Test:** giữ riêng để đánh giá cuối cùng sau khi chốt cấu hình.

Quy tắc bắt buộc:

1. Chia theo nhóm tin/xe; các quan sát của cùng nhóm không xuất hiện ở hai tập khác nhau.
2. Lưu danh sách định danh quan sát/nhóm của từng tập, seed và quy tắc chia.
3. Nếu mục tiêu là tin mới trong tương lai, đặt các mốc thời gian để Train đứng trước Validation và Test. Dùng thời điểm thu thập/lần đầu quan sát có thể kiểm chứng; ngày đăng tin có thể được nguồn làm mới.
4. Nhóm đã xuất hiện ở tập trước phải được loại khỏi tập đánh giá tin mới ở giai đoạn sau. Ghi số mẫu bị loại; không chuyển quan sát tương lai về Train.
5. Khi chưa có lịch sử thời gian đủ rộng, dùng holdout theo nhóm và công bố rằng chưa đánh giá được khả năng dự đoán tương lai.
6. Các nhóm có ít mẫu hoặc category chưa xuất hiện ở Train phải được báo cáo khi đánh giá.

Tham khảo [nguyên tắc chia tập theo nhóm và thời gian](https://scikit-learn.org/stable/modules/cross_validation.html). Nhóm tự cài bộ chia bằng Python/NumPy cho dự án.

### 5.3. Feature Engineering

| Feature | Cách tính / quy tắc |
| --- | --- |
| `car_age` | `năm(crawl_time theo UTC+7) - year` cho từng quan sát lịch sử |
| `mileage_per_year` | `mileage / car_age` nếu tuổi > 0; nếu tuổi = 0 thì để thiếu và thêm cờ thích hợp |
| `mileage_missing` | 1 khi nguồn chưa có kilomet; 0 khi có kilomet hợp lệ, bao gồm giá trị 0 |
| `vehicle_category` | Nhóm loại xe từ thuộc tính đã biết; ánh xạ cố định có phiên bản |
| `brand_category` | Nhóm hãng nếu có cơ sở định nghĩa rõ; nếu học từ dữ liệu thì chỉ fit trên Train |
| `trim`, `engine_capacity_l`, `seats` | Chỉ dùng khi trích xuất có căn cứ và mức độ thiếu đã được đánh giá |

Khi dự đoán mới, tính `car_age` theo thời điểm định giá được truyền vào; mặc định là thời điểm yêu cầu dự đoán theo UTC+7. Mô hình phải sử dụng cùng quy tắc tuổi xe trong huấn luyện và dự đoán. Lưu mốc thời gian khi cần tái lập một dự đoán lịch sử.

`price`, `price_segment` tính từ giá thật, `price_per_km` và mọi biến suy ra từ giá thật không được dùng làm đầu vào dự đoán `price`. `price_segment` có thể dùng để báo cáo sai số sau khi đã có dự đoán.

Trong bản đầu, `listing_id`, `snapshot_id`, `url`, `image`, `title`, `posted_at` và timestamp thô phục vụ truy vết/kiểm tra/chia tập. `crawl_time` được dùng để tính tuổi xe và tổ chức đánh giá theo thời gian. Nếu bổ sung feature từ nội dung tin về sau, cần kiểm tra việc chứa trực tiếp giá và khả năng biết thông tin đó khi dự đoán.

### 5.4. Điền thiếu, encoding và scaling

- Số thiếu: điền median học trên Train, lưu thêm cờ thiếu khi có ích. Trường không áp dụng, như dung tích động cơ đốt trong của xe điện, phải được phân biệt trong quy tắc dữ liệu.
- Biến phân loại thiếu: dùng nhãn `unknown`; phân biệt category chưa thấy và xử lý bằng quy tắc đã lưu.
- One-Hot Encoding cho nhóm không có thứ tự. Gộp category hiếm theo số lượng chỉ dựa trên Train.
- Linear Regression: ưu tiên Standardization cho biến số; lưu mean/std, xử lý cột có phương sai bằng 0 và kiểm tra các cột phụ thuộc tuyến tính.
- Decision Tree và Random Forest: dùng encoding nhất quán; không bắt buộc scale biến số.
- Min-Max Scaling là lựa chọn thử nghiệm, không phải bước nối tiếp bắt buộc sau Standardization.
- Thống kê điền thiếu, ngưỡng outlier học từ phân bố, vocabulary, ánh xạ category hiếm và scaler đều chỉ fit trên Train.
- Mọi tập đánh giá được transform bằng tham số của Train; không fit lại trên dữ liệu dự đoán.

**Đầu ra:** bộ chia tập có thể tái lập và pipeline `fit`/`transform` dùng được cho dữ liệu mới.

## 6. Giai đoạn 4 - Baseline và ML Engine tự cài

Thứ tự bắt buộc: **Baseline -> Linear Regression bằng Batch Gradient Descent -> Decision Tree -> Random Forest**.

### 6.1. Baseline

- [ ] Dự đoán bằng trung vị giá toàn bộ Train.
- [ ] Dự đoán bằng trung vị giá theo `(brand, model)` khi nhóm có đủ mẫu.
- [ ] Nếu nhóm thiếu mẫu hoặc chưa thấy: fallback về trung vị theo hãng đủ mẫu, rồi trung vị toàn Train.
- [ ] Khởi đầu với `min_group_size=20` cho baseline theo nhóm; lưu cấu hình và chỉ điều chỉnh bằng Validation.
- [x] Fit lại baseline chỉ trên phần train của mỗi fold khi dùng Cross Validation.

Baseline và mô hình ML phải được đánh giá trên cùng tập, cùng giá đích, cùng đơn vị và cùng chính sách chọn quan sát. Báo cáo cả baseline toàn cục và baseline theo nhóm.

### 6.2. Linear Regression

- [ ] Cài `fit(X, y)`, `predict(X)`, intercept, MSE và gradient bằng NumPy.
- [ ] Cài Batch Gradient Descent; cấu hình learning rate, số vòng lặp tối đa và tiêu chí hội tụ.
- [ ] Lưu lịch sử loss; kiểm tra shape, giá trị hữu hạn và tình trạng phân kỳ.
- [ ] Có thể đổi giá đích sang triệu đồng để tính toán; lưu phép đổi và trả dự đoán/metric về đúng đơn vị.
- [ ] Kiểm tra gradient bằng sai phân hữu hạn và dữ liệu nhỏ biết trước nghiệm.
- [ ] Đối chiếu nghiệm với `np.linalg.lstsq` trên bài toán nhỏ phù hợp.

Normal Equation dùng để giải thích và đối chiếu trên dữ liệu nhỏ: chỉ giải trực tiếp khi điều kiện ma trận cho phép; tránh mặc định tính `inv(X.T @ X)`. Kiểm tra hạng ma trận vì encoding hãng/model và intercept có thể tạo phụ thuộc tuyến tính. `np.linalg.lstsq` hoặc `pinv` là công cụ đại số tuyến tính để tham chiếu, phần học bằng Gradient Descent vẫn do nhóm tự cài. Tham khảo [NumPy least squares](https://numpy.org/doc/stable/reference/generated/numpy.linalg.lstsq.html).

Ridge là bước mở rộng ưu tiên khi pipeline cơ bản ổn định. SGD, Mini-batch Gradient Descent và Lasso thuộc phần mở rộng, không chặn việc hoàn thành ba mô hình chính.

### 6.3. Decision Tree Regressor

- [ ] Xây dựng Node, feature chia, threshold và dự đoán tại lá bằng trung bình nhãn train ở lá.
- [ ] Chọn phép chia theo giảm tổng sai số bình phương; xét kích thước hai nhánh khi so sánh.
- [ ] Cài đệ quy và các điều kiện dừng: `max_depth`, `min_samples_split`, `min_samples_leaf`, không còn phép chia cải thiện.
- [ ] Xử lý feature hằng, nhãn hằng và tập nhỏ.
- [ ] Dùng pipeline điền thiếu đã fit; không để NaN đi qua phép so sánh một cách ngầm định.
- [ ] Cài `predict` và lưu/tải cấu trúc cây.

### 6.4. Random Forest Regressor

- [ ] Bootstrap các quan sát trong Train cho từng cây.
- [ ] Lấy ngẫu nhiên một tập feature ứng viên mới ở mỗi node chia.
- [ ] Huấn luyện nhiều cây và dự đoán bằng trung bình dự đoán của các cây.
- [ ] Quản lý seed để tái lập cả bootstrap và chọn feature.
- [ ] Điều chỉnh số cây, `max_features`, độ sâu và số mẫu tối thiểu ở lá bằng Validation/CV.
- [ ] Ghi thời gian huấn luyện và dự đoán để đánh giá chi phí của bản tự cài.

### 6.5. Thành phần dùng chung và kiểm thử

- [ ] Interface `fit`, `predict`, `save_model`, `load_model` thống nhất.
- [ ] Cấu hình hyperparameters, schema đầu vào và thứ tự feature được lưu rõ ràng.
- [ ] Kiểm thử bằng ví dụ tính tay hoặc nghiệm đã biết, gồm dữ liệu hằng và dữ liệu suy biến.
- [ ] Kiểm tra kết quả trước/sau save-load tương đương trong dung sai quy định.
- [ ] Kiểm tra không có nhóm trùng xuyên tập và preprocessing không học từ Validation/Test.

**Đầu ra:** hai baseline và ba mô hình có thể huấn luyện, dự đoán, lưu/tải và kiểm tra độc lập.

## 7. Giai đoạn 5 - Huấn luyện và lựa chọn mô hình

1. Đóng phiên bản dataset, danh sách split và cấu hình trước khi chạy so sánh.
2. Chạy baseline và Linear Regression trên cùng pipeline dữ liệu.
3. Chỉ triển khai thực nghiệm Decision Tree rồi Random Forest khi pipeline cơ bản chạy hoàn chỉnh.
4. Chọn cấu hình bằng MAE trên Validation; dùng RMSE, độ ổn định giữa nhóm và chi phí tính toán làm thông tin bổ sung.
5. Giới hạn số cấu hình thử để phù hợp thời gian tự cài và quy mô dữ liệu.

Có hai phương án lựa chọn mô hình:

- **Holdout:** dùng Train/Validation/Test cố định, tôn trọng nhóm và thời gian khi phù hợp.
- **Cross Validation:** giữ Test cố định, dùng phần phát triển gồm Train + Validation để chia fold theo nhóm hoặc các cửa sổ thời gian. Mỗi fold fit lại preprocessing, baseline và mô hình chỉ trên phần train của fold.

Chỉ dùng K-Fold ngẫu nhiên khi đã có cơ sở coi các mẫu độc lập và cách đánh giá đó khớp mục tiêu. Số lượng mẫu tăng không tự giải quyết trùng xe hoặc phụ thuộc thời gian.

Sau khi chốt cấu hình, có thể fit lại preprocessing và mô hình trên phần phát triển Train + Validation, rồi đánh giá Test một lần cho kết luận cuối cùng. Nếu tiếp tục sửa mô hình dựa trên Test, phải ghi nhận Test đã tham gia phát triển và cần tập đánh giá mới để đưa ra kết luận độc lập.

### Nhật ký thực nghiệm

Mỗi run lưu tối thiểu:

- `run_id`, thời gian chạy, phiên bản code/commit, phiên bản Python và dependencies.
- `dataset_id`, hash nội dung dữ liệu đầu vào, danh sách snapshot nguồn và phiên bản schema/quy tắc làm sạch.
- Quy tắc chọn quan sát, mã nhóm, danh sách ID từng split/fold, mốc thời gian và seed.
- Feature được chọn, thứ tự cột, cấu hình và tham số đã fit của preprocessing.
- Tên mô hình, hyperparameters, seed và trạng thái hội tụ/thất bại.
- Metric tổng thể/theo nhóm, số mẫu, thời gian chạy và đường dẫn model artifact.

## 8. Giai đoạn 6 - Đánh giá và so sánh

### Metrics

| Metric | Vai trò | Đơn vị báo cáo |
| --- | --- | --- |
| MAE | Chỉ số chính để chọn và so sánh mô hình | Triệu đồng/xe, tính từ sai số trên thang giá gốc |
| RMSE | Bổ sung góc nhìn về các sai số lớn | Triệu đồng/xe |
| MSE | Loss và kiểm tra kỹ thuật | VND² hoặc (triệu đồng)², ghi rõ thang đo |
| R² | Tham khảo mức giải thích biến thiên | Không có đơn vị; có thể âm |

Tự cài các metric và kiểm thử bằng ví dụ nhỏ tính được bằng tay. Với tập ít hơn hai mẫu hoặc nhãn thật hằng, quy định rõ R² không xác định trong các trường hợp đó và báo `null` kèm lý do, thay vì âm thầm tạo một điểm số để so sánh.

### Báo cáo kết quả

- [ ] So sánh hai baseline, Linear Regression, Decision Tree và Random Forest trên cùng tập đánh giá.
- [x] Báo MAE, RMSE, R² và số mẫu; grouped CV lưu metric từng fold, pooled OOF và mean/std fold.
- [ ] Báo mức thay đổi MAE so với từng baseline; trường hợp MAE baseline bằng 0 không tính tỷ lệ phần trăm.
- [ ] Vẽ Actual Price vs Predicted Price và residual plot trên thang giá gốc.
- [ ] Phân tích sai số theo hãng/model, tuổi xe, khu vực, loại xe và phân khúc giá thật; luôn kèm số mẫu.
- [ ] Tách nhóm category chưa thấy ở Train hoặc nhóm ít mẫu để công bố giới hạn.
- [ ] Phân tích underfitting, overfitting, mẫu sai nhiều và chi phí tính toán.
- [ ] Ghi nhận kết quả khi mô hình chưa vượt baseline; tìm nguyên nhân bằng dữ liệu phát triển.

Không đặt sẵn một ngưỡng R² để bảo đảm đề tài thành công. Kết luận dựa trên bằng chứng thực nghiệm, sai số có ý nghĩa với nhóm xe mục tiêu và giới hạn của dữ liệu.

Nếu có biến đổi giá như log trong thử nghiệm mở rộng, lưu phép biến đổi và đánh giá cuối cùng sau khi đổi dự đoán về VND. Khoảng dự đoán chỉ được hiển thị khi có phương pháp hiệu chỉnh và kiểm tra độ bao phủ phù hợp.

## 9. Giai đoạn 7 - Lưu pipeline và chức năng dự đoán

- [ ] Lưu model cùng imputer, encoder, scaler, vocabulary, feature order và phiên bản schema.
- [ ] Lưu quy tắc tính tuổi xe, múi giờ, đơn vị và phép biến đổi giá nếu có.
- [ ] Kiểm tra đầu vào, tình trạng xe đã qua sử dụng, loại xe và phạm vi hỗ trợ.
- [ ] Nhận thời điểm định giá hoặc dùng thời điểm yêu cầu hiện tại theo UTC+7 để tính tuổi xe.
- [ ] Transform bằng tham số đã lưu và gọi mô hình.
- [ ] Trả kết quả bằng VND, diễn đạt rõ đây là ước lượng giá rao bán.
- [ ] Kiểm tra save-load và dự đoán cùng một đầu vào cho kết quả tương đương.
- [ ] Xây API hoặc giao diện demo sau khi hàm dự đoán chạy hoàn chỉnh.
- [ ] Hiển thị giới hạn khi nhóm xe ít dữ liệu hoặc category chưa thấy trong Train.

**Đầu ra:** một artifact đủ để khôi phục toàn bộ quá trình dự đoán và demo nhận thông tin xe mới.

## 10. Cấu trúc source code đề xuất

Giữ package `car_crawler` hiện có. Bổ sung package ML bên cạnh để tiếp nhận dữ liệu có schema rõ ràng.

```text
car-crawler/
├── car_crawler/                 # Package crawler hiện có
│   ├── config/
│   ├── core/
│   ├── spiders/
│   ├── parsers/
│   ├── pipelines/
│   ├── storage/
│   └── utils/
├── car_price_ml/                # Các module ML dự kiến xây dựng
│   ├── data/                   # Tạo dataset, manifest, nhóm và split
│   ├── preprocessing/          # Cleaner, imputer, encoder, scaler, features
│   ├── models/                 # Baseline, linear regression, tree, forest
│   ├── evaluation/             # Metrics, CV và báo cáo
│   ├── training/               # Train và lựa chọn cấu hình
│   └── prediction/             # Nạp pipeline và dự đoán
├── data/
│   ├── checkpoints/            # Checkpoint crawler hiện có
│   ├── logs/
│   ├── raw/                    # Dữ liệu/response gốc của crawler
│   ├── processed/              # Dữ liệu chuẩn hóa của crawler
│   └── ml/<dataset_id>/        # Dataset ML dẫn xuất đã đóng phiên bản
│       ├── observations.csv
│       ├── manifest.json
│       └── splits.json
├── notebooks/                  # EDA và trình bày thực nghiệm
├── tests/                      # Giữ kiểm thử crawler, bổ sung kiểm thử ML
├── reports/                    # Báo cáo chất lượng, EDA và đánh giá
├── experiments/<run_id>/       # Cấu hình, metric và nhật ký mỗi run
├── saved_models/<run_id>/      # Model và toàn bộ tiền xử lý đã fit
├── docs/
├── requirements.txt
└── README.md
```

Đây là cấu trúc đích; các thư mục ML được tạo khi triển khai từng mốc. Các file CSV crawler hiện có tiếp tục là đầu vào có thể truy vết; bộ dữ liệu ML lọc xe cũ được xuất ra phiên bản riêng. Logic dùng khi dự đoán nằm trong package, notebook gọi lại logic đó để tránh sai khác giữa thực nghiệm và demo.

## 11. Phân chia công việc nhóm tham khảo

| Thành viên | Phụ trách chính | Kết quả |
| --- | --- | --- |
| 1 | Crawler, schema, chất lượng dữ liệu và EDA | Dataset có phiên bản và báo cáo |
| 2 | Nhóm/split dữ liệu và preprocessing | Pipeline fit/transform, kiểm tra leakage |
| 3 | Baseline, Linear Regression và Decision Tree | Thuật toán tự cài và kiểm thử |
| 4 | Random Forest, evaluation và tích hợp | Thực nghiệm, lưu pipeline và demo |

Cả nhóm thống nhất schema, đơn vị, interface và format artifact trước khi tích hợp. Khối lượng được điều chỉnh theo tiến độ; mọi thành viên cần hiểu thuật toán và cách đánh giá để trình bày đề tài.

## 12. Các mốc triển khai và tiêu chí nghiệm thu

| Mốc | Công việc | Tiêu chí nghiệm thu |
| --- | --- | --- |
| 1. Schema và chất lượng dữ liệu | Trích xuất tình trạng/số chỗ/dung tích/phiên bản, tạo tập xe cũ, kiểm tra parser và báo cáo chất lượng | Mọi dòng tập ML có bằng chứng `used`, truy vết về raw được, số lượng và lý do loại được đối soát; báo cáo thiếu/trùng/độ phủ và phạm vi loại xe |
| 2. Dataset và baseline | Mở rộng khoảng 500–1.000 tin xe cũ riêng biệt, đóng phiên bản dataset, chia tập và fit preprocessing | Có manifest/hash, split disjoint theo nhóm, quy tắc thời gian rõ ràng; hai baseline và toàn bộ pipeline chạy được |
| 3. Linear Regression | Batch Gradient Descent, metric và lưu/tải pipeline | Kiểm thử số học/gradient đạt dung sai; báo loss, MAE/RMSE trên Validation và so với baseline trên cùng tập |
| 4. Tree và Forest | Cài hai thuật toán, chọn cấu hình bằng Validation/CV | Có kiểm thử phép chia cây/seed, metric từng cấu hình, chi phí chạy; preprocessing được fit riêng từng fold |
| 5. Đánh giá cuối và demo | Chốt cấu hình, fit lại trên phần phát triển, đánh giá Test, hoàn thiện hàm dự đoán và giao diện | Báo cáo kết quả cuối kèm số mẫu và giới hạn; pipeline save-load tái lập dự đoán; demo cùng quy tắc tuổi xe/đơn vị |

Mốc dữ liệu chỉ hoàn tất khi báo cáo và quy tắc kiểm soát chất lượng đã có, không chỉ khi đạt số dòng mục tiêu. Kết quả chưa vượt baseline vẫn phải được báo cáo trung thực.

## 13. Checklist tổng tiến độ

- [x] Có mã nguồn crawler với các thành phần tách riêng.
- [x] Có các cơ chế phân trang, retry, checkpoint và lưu raw trong mã nguồn.
- [x] Chạy Bonbanh có giới hạn và thu được 9 tin ngày 10/11/2026.
- [x] Kiểm tra phân trang qua nhiều lượt giới hạn 100 URL; hành vi lỗi có kiểm thử hồi quy, tiếp tục theo dõi khi tăng quy mô.
- [x] Bổ sung schema, lọc xe đã qua sử dụng và kiểm tra trường còn thiếu.
- [x] Có báo cáo chất lượng và quy tắc chọn phạm vi loại xe 4–9 chỗ.
- [x] Tạo dataset có phiên bản, nhóm trùng theo source/listing_id và split có thể tái lập.
- [x] Có thống kê/biểu đồ EDA cơ bản trên Train và pipeline preprocessing; EDA sâu còn tiếp tục.
- [x] Có hai baseline trung vị giá.
- [x] Cài Linear Regression bằng Batch Gradient Descent và đối chiếu nghiệm.
- [x] Cài Decision Tree và Random Forest; kiểm thử split SSE, bootstrap/seed và save-load.
- [x] Cài và kiểm thử MAE, MSE, RMSE, R².
- [x] So sánh năm cấu hình mặc định bằng Validation; sau đó grouped CV 5-fold với 9 cấu hình trên dữ liệu phát triển, preprocessing fit riêng từng fold.
- [x] Lưu cấu hình, dữ liệu và artifact thực nghiệm đầu tiên.
- [x] Đánh giá Test một lần cho run đã cố định, kèm số mẫu và metric theo nhóm; còn mở rộng phân tích sai số.
- [x] Lưu/tải toàn bộ pipeline và demo bằng CLI dự đoán.
- [x] Grouped CV có OOF/metric/model từng fold, hash và kiểm tra Test-poisoning; đối chiếu nguồn cho 35 cờ kilomet thấp.
- [x] Refit ứng viên CV trên 436 mẫu development, cố định policy trước thu thập và đánh giá 100 nhóm tin mới không chồng nhóm đã thấy.
- [x] Lưu/cached kết quả Test, kiểm tra khôi phục, biểu đồ và phân tích sai số theo nhóm giá; audit 50 cờ kilomet thấp khớp nguồn.
- [x] Ledger vai trò nhóm, rà soát 647 HTML/seller/ứng viên đăng lại; dataset development 469 loại nhóm Test lịch sử và ứng viên liên quan, train kiểm tra ledger trước fit; 107 test.
- [ ] Mở rộng chất lượng/độ phủ và nhận diện xe đăng lại; đánh giá thời gian khi có lịch sử và API/giao diện demo nếu cần.

Các ô đã đánh dấu chỉ xác nhận đúng nội dung mô tả, không xác nhận crawler đã sẵn sàng thu thập quy mô lớn.

## 14. Nguyên tắc cần tuân thủ

1. Tập ML tập trung vào xe đã qua sử dụng, có quy tắc phạm vi và bằng chứng nguồn.
2. `Car Age` tính theo thời điểm quan sát của từng mẫu; dự đoán mới dùng thời điểm định giá.
3. Giá đích là giá rao bán và mọi metric cuối được giải thích trên thang giá gốc.
4. Thuật toán ML cốt lõi do nhóm tự cài bằng Python/NumPy.
5. Test độc lập với quá trình chọn feature, làm sạch theo phân bố, tuning và lựa chọn mô hình.
6. Cùng nhóm tin/xe không đi qua nhiều tập; đánh giá thời gian không dùng quan sát tương lai để train.
7. Tiền xử lý, baseline và mô hình chỉ học trên Train hoặc phần train của fold.
8. Bảo toàn raw và ghi lại mọi phép lọc/sửa trên dữ liệu dẫn xuất.
9. Có kiểm thử có ý nghĩa và nhật ký đủ để tái lập.
10. Kết luận theo độ phủ thực tế; báo rõ nhóm nhỏ, nhóm chưa thấy và kết quả chưa vượt baseline.

## 15. Công nghệ sử dụng

| Thành phần | Công nghệ |
| --- | --- |
| Ngôn ngữ | Python 3.11+ theo môi trường crawler |
| Tính toán và thuật toán tự cài | NumPy, Python Standard Library |
| HTTP và phân tích HTML hiện có | Requests, BeautifulSoup |
| Dữ liệu và checkpoint | CSV, JSON, SQLite |
| Trực quan hóa | Matplotlib |
| Kiểm thử | `unittest` hiện có; có thể dùng Pytest khi có nhu cầu cụ thể |
| Quản lý phiên bản | Git, manifest/hash dataset và khóa phiên bản dependencies |
| Phát triển | VS Code |

Pandas có thể dùng cho thao tác dữ liệu nếu quy định môn học cho phép. Tài liệu Scikit-learn được dùng làm nguồn tham khảo phương pháp; các thuật toán ML và bộ chia tập trong dự án vẫn tự triển khai.

## 16. Việc triển khai tiếp theo

1. Đọc `docs/PROJECT_STATE.md`, `docs/EXPERIMENT_004.md` và `docs/ML_REVIEW.md`. Đã có prototype raw -> quality -> CV -> refit -> Test nhóm mới -> predict, ledger và dataset development 469; 107 kiểm thử. Model hiện tại vẫn từ đợt 003, chưa fit phiên bản mới.
2. Giữ run/model/policy/Test đã đóng băng. Test của thực nghiệm 001 và 003 đã được xem; không tái sử dụng làm Test chưa xem cho các thay đổi mô hình tiếp theo.
3. Ưu tiên hai cặp nghi vấn Camry/Lexus trong báo cáo 004, đặc biệt cặp Lexus còn trong development trước CV. Cặp Camry nằm qua Train/Test cũ là nguy cơ trùng xe, chưa xác nhận; giữ kết quả lịch sử với giới hạn này. 50 cờ kilomet chỉ khớp nguồn, chưa xác minh thực tế; seller_type xác nhận 461/647, còn 186 thiếu.
4. Mở rộng dữ liệu theo nhóm ít mẫu; mỗi lượt tối đa 100 URL/delay >=2 giây, quality sau mỗi lượt. Chạy prepare-data -> build-usage -> review-listings -> prepare-development; train cần --usage-id khi có ledger. Phát triển trên development/CV đã kiểm soát nhóm và chốt policy trước khi lấy Test mới.
5. Đánh giá thời gian khi có đủ lịch sử; API/giao diện khi cần. Giữ CLI, artifact và điểm neo có thể khôi phục.
