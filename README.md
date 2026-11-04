# Car Crawler

Crawler thu thập dữ liệu xe bằng Python 3.11, tự xây dựng theo thiết kế;
không dùng Scrapy. Engine, scheduler, downloader, parser và pipeline tách riêng.
Bản hiện tại chạy đơn luồng, hỗ trợ Bonbanh, Chợ Tốt Xe và spider JSON-LD mẫu.

## Cài đặt và chạy

Yêu cầu Python 3.11 trở lên. Mở PowerShell trong thư mục repository sau khi clone:

```powershell
python -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
```

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --source bonbanh --max-pages 10
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --source chotot --max-pages 10
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --source all --max-pages 20 --delay 2
```

`--source all` chạy hai nguồn lần lượt. `--max-pages` giới hạn URL xử lý mỗi
nguồn trong mỗi lần chạy, gồm URL lỗi/bị robots từ chối; không phải số tin xe.
Mỗi lệnh mới tạo snapshot riêng có thời gian UTC+7 và hậu tố duy nhất;
không ghi đè snapshot cũ. `crawl_time` dùng ISO 8601 UTC.
Spider theo link phân trang và trang chi tiết để lấy thông số; không tải ảnh.

## Checkpoint và resume

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler runs
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --resume SNAPSHOT_ID --max-pages 100
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --resume SNAPSHOT_ID --retry-failed --max-pages 10
```

Thay `SNAPSHOT_ID` bằng `run_id` được in khi chạy. Ctrl+C lưu trạng thái và
xuất CSV; khi bị tắt đột ngột, URL đang xử lý được trả lại hàng đợi lúc resume.
URL failed chỉ được thử lại khi có `--retry-failed`. URL bị robots từ chối
không được đưa vào hàng đợi lại.

`complete` nghĩa là queue đã hết và không còn URL failed;
`completed_with_errors` nghĩa là queue đã hết nhưng còn lỗi;
`paused` nghĩa là đạt giới hạn và còn queue. `unavailable` nghĩa là nguồn
báo quá tải sau khi hết retry, cần đợi rồi resume với `--retry-failed`.
`blocked` là dừng do kiểm soát truy cập; `interrupted` là bị dừng giữa chừng.

SQLite lưu URL, trạng thái, dữ liệu và khóa `(snapshot, source, listing_id)`.
Lưu tin, thêm link và hoàn tất URL diễn ra trong cùng một transaction.
CSV được xuất định kỳ và khi kết thúc bằng file tạm rồi thay thế nguyên tử.
Nếu bị tắt giữa lúc xuất, chạy `export` để tái tạo CSV từ SQLite.
Một thư mục dữ liệu chỉ cho phép một tiến trình ghi; dùng `--data-dir` khác
cho công việc độc lập.

## Dữ liệu đầu ra

```text
data/
  checkpoints/crawler.sqlite3
  logs/<source>_<snapshot>.log
  raw/<source>_<snapshot>.csv
  raw/responses/<source>/<snapshot>/<url-hash>.html hoặc .json
  raw/responses/<source>/<snapshot>/<url-hash>.meta.json
  processed/<source>_<snapshot>.csv
```

CSV dùng UTF-8 có BOM để Excel đọc tiếng Việt. Raw giữ các trường gốc,
`price_raw`, `mileage_raw`, `raw_json` và lý do loại tin. Processed chứa:

```text
source, listing_id, title, brand, model, year, price, mileage, fuel,
transmission, body_type, origin, location, seller_type, posted_at,
url, image, crawl_time
```

Giá là số nguyên VND; kilomet là số nguyên. Tin thiếu ID/URL/nguồn, giá không
hợp lệ hoặc năm ngoài khoảng hợp lệ được đưa vào raw với `valid=False`.
Kilomet chưa có được để trống; kilomet được cung cấp nhưng không parse được
thì tin bị loại. Trường tùy chọn chưa biết được để trống, không đoán mã của website.
Thời gian đăng tương đối được giữ trong raw; chỉ ngày/thời gian xác định mới
được đưa vào `posted_at` chuẩn hóa.

Gộp các snapshot để chuẩn bị dữ liệu ML:

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler export
& '.\.venv\Scripts\python.exe' -m car_crawler export --run-id SNAPSHOT_ID --output data/processed/snapshot.csv
```

File tổng hợp mặc định là `data/processed/cars_clean.csv`, có thêm `snapshot_id`.
Các lần quan sát cùng tin ở các snapshot khác nhau được giữ để phân tích lịch sử.
Khi huấn luyện, cần chia tập theo thời gian/nhóm tin để tránh lặp tin giữa các tập;
không dùng `price_per_km` làm feature để dự đoán chính `price`.

## Cấu hình

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --help
```

Mặc định: delay 1 giây/host, timeout 15 giây, tối đa 3 lần retry sau lần đầu,
backoff 1 giây cộng jitter, sâu 3 tầng link, tối đa 10.000 URL/snapshot,
response tối đa 5 MB sau giải nén, xuất CSV mỗi 25 URL.
`--start-url` có thể lặp cho một nguồn nhưng phải thuộc phạm vi spider.
`--max-depth` tính cả link phân trang.

Retry áp dụng cho lỗi kết nối và HTTP 429/500/502/503/504, có xử lý `Retry-After`.
Bonbanh đôi khi trả trang thông báo máy chủ quá tải với HTTP 200. Adapter
nhận diện thông báo đó và yêu cầu downloader retry, đợi ít nhất 30 giây hoặc
thời gian meta refresh lớn hơn. Các lỗi HTTP và lỗi nội dung dùng chung giới hạn
`--retries`. Nếu vẫn quá tải, crawler lưu response cuối và dừng nguồn để giữ queue.
Mỗi retry và redirect đều chịu rate limiter. Crawler kiểm tra robots.txt theo
User-Agent, áp dụng Crawl-delay/Request-rate và dừng nguồn khi nhận 401/403,
429 kéo dài hoặc trang challenge được nhận diện. robots.txt không tải được
thì không giả định được phép crawl; 404/410 là ngoại lệ.
Không giải CAPTCHA, không đăng nhập hoặc vượt kiểm soát truy cập.
Cần kiểm tra điều khoản nguồn trước khi chạy thu thập lớn.

## Kiến trúc và mở rộng

```text
car_crawler/
  config/settings.py
  core/{engine,scheduler,downloader,rate_limiter,retry,response}.py
  spiders/{base_spider,chotot,bonbanh,other_site}.py
  parsers/{common,chotot_parser,bonbanh_parser,other_parser}.py
  pipelines/{pipeline,normalizer,validator,csv_writer}.py
  storage/{checkpoint,seen,lock}.py
  utils/{logger,url,text}.py
  main.py
```

Thêm parser trả `ParseResult(items, urls)`, lớp kế thừa `BaseSpider`, rồi đăng ký
trong `spiders.SPIDERS`; không sửa engine. Parser không gửi HTTP/ghi file;
pipeline không gửi HTTP. Spider mẫu đọc `Car`/`Product` JSON-LD, link có
`data-listing` và link phân trang:

```powershell
& '.\.venv\Scripts\python.exe' -m car_crawler crawl --source jsonld --start-url https://your-source.example/cars
```

Chợ Tốt đọc JSON nhúng `__NEXT_DATA__` và nhãn tham số chi tiết; Bonbanh đọc
breadcrumb và bảng thông số. Nếu website đổi cấu trúc, trang không nhận diện
được được ghi failed cùng response thô. Không render JavaScript.
Fixture kiểm thử là dữ liệu tổng hợp, không chứa liên hệ người bán.

## Kiểm thử

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
& '.\.venv\Scripts\python.exe' -m pip check
```

Exit code: 0 = thành công (có thể còn queue do đạt giới hạn);
1 = lỗi cấu hình/I/O; 2 = có URL failed hoặc nguồn bị chặn; 130 = Ctrl+C.
Concurrency, lịch chạy tự động và huấn luyện ML là các giai đoạn tiếp theo.
Windows Task Scheduler có thể gọi lệnh crawl để tạo snapshot định kỳ.

Có thể thay `-m car_crawler` bằng `main.py` hoặc `spider.py` trong các lệnh trên.
`requirements.lock.txt` ghi các phiên bản đã được cài và kiểm thử.

## Bản lưu mã nguồn

Không kèm môi trường ảo, dữ liệu thu thập, SQLite hoặc log cá nhân. Các fixture trong `tests/fixtures` là dữ liệu tổng hợp. Kiểm tra lại ngày 2026-11-04: 26 kiểm thử offline và localhost thành công; không chạy thu thập web trong lần rà soát này.
