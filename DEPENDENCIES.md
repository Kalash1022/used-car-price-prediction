# Thư viện cho hệ thống thu thập dữ liệu xe

Python hiện tại: 3.11.9, Windows 64-bit.

Đã kiểm tra ngày 2026-10-08 bằng `pip install --dry-run --ignore-installed
--only-binary=:all: --no-cache-dir -r requirements.txt lxml`: resolver chọn
requests 2.34.2, beautifulsoup4 4.15.0 và lxml 6.1.3, có wheel tương thích
với môi trường hiện tại. Đây chỉ là kiểm tra khả năng cài; chưa cài hoặc chạy
thử các gói bên ngoài. Các module chuẩn trong bảng bên dưới đã import thành
công; SQLite tích hợp là 3.45.1.

## Phụ thuộc cho crawler đơn luồng

| Gói | Vai trò |
| --- | --- |
| requests | HTTP GET, Session, kết nối dùng lại, headers, timeout, redirect và giải mã response |
| beautifulsoup4 | Phân tích HTML, tìm phần tử và trích xuất nội dung bằng CSS selector |

Danh sách nằm trong `requirements.txt`. Đây là các thư viện cơ bản; Engine,
Scheduler, Spider, retry và rate limiter sẽ do project tự xây dựng theo thiết kế.

`pip` tự giải quyết các phụ thuộc gián tiếp của hai gói này.

## Thư viện có sẵn trong Python

| Module | Vai trò |
| --- | --- |
| collections | deque cho hàng đợi; set tích hợp dùng để chống trùng |
| csv, json | CSV UTF-8, response JSON và lưu dữ liệu thô |
| sqlite3 | Lưu trạng thái hàng đợi, URL đã xử lý và khóa tin theo snapshot |
| logging | Log request, retry, parse, lưu tin và lỗi |
| time, random | Rate limiting và backoff có jitter |
| urllib.parse, urllib.robotparser | Xử lý URL và robots.txt |
| re, decimal, unicodedata | Chuẩn hóa giá, kilomet và văn bản tiếng Việt |
| dataclasses, datetime, pathlib | Schema, timestamp và đường dẫn |
| unittest | Kiểm thử engine, parser, pipeline và resume |

SQLite không cần cài server hoặc gói riêng. CSV không yêu cầu pandas.
Retry cần giới hạn số lần và xử lý Retry-After; requests không tự cung cấp
chính sách retry của project.

## Chỉ bổ sung khi có nhu cầu

- `lxml`: parser HTML/XML bổ sung. BeautifulSoup có thể dùng `html.parser`
  tích hợp trong Python trước.
- `pandas`, `scikit-learn`: làm sạch dataset và huấn luyện ở giai đoạn ML.
- `httpx` hoặc `aiohttp`: cân nhắc khi triển khai concurrency bất đồng bộ.
- `playwright`: chỉ khi nguồn cần render JavaScript và cho phép truy cập;
  không dùng để vượt CAPTCHA hoặc cơ chế kiểm soát truy cập.

Không sử dụng Scrapy theo yêu cầu thiết kế.

## Cài trong môi trường riêng của project khi triển khai

Chạy PowerShell từ `D:\ML`:

```powershell
& 'C:\Users\Admin\AppData\Local\Programs\Python\Python311\python.exe' -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' -m pip check
```

File requirements hiện quy định khoảng phiên bản. Khi cài và kiểm thử thành
công, khóa các phiên bản đã xác nhận để tái lập môi trường.

Đã cài `requests` và `beautifulsoup4` cùng phụ thuộc gián tiếp vào `D:\ML\.venv`
để triển khai `car_crawler`. `pip check` thành công. Phiên bản cụ thể nằm trong
`requirements.lock.txt`; có thể cài file lock để tái lập môi trường đã kiểm thử.
`lxml` vẫn là tùy chọn và chưa được cài.
