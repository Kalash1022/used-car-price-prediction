# Các tập dữ liệu cho mô hình dự đoán giá xe

Nguồn: `D:\DATA\data\datasets\used-cars-v1-cefc90b244c173b6\observations.csv`.
Dataset ML dẫn xuất: `used-cars-v1-dec485021d010071`. Seed chia: 42.

| Tệp | Số dòng | Mục đích |
| --- | ---: | --- |
| `train.csv` | 33.762 | Fit tiền xử lý và mô hình |
| `validation.csv` | 7.233 | Chọn mô hình theo MAE |
| `test.csv` | 6.970 | Giữ riêng để đánh giá sau khi chọn mô hình |

Đã giữ riêng 699 dòng có liên hệ với Test lịch sử: 281 tin trùng nhóm và 418 tin
nghi trùng theo ảnh hoặc thuộc tính. Đây là ứng viên, chưa xác nhận là cùng xe.
Tin nghi trùng trong phần còn lại được gom về cùng tập; phương pháp không đảm bảo
phát hiện mọi xe đăng lại. Trên 6.411 tin, kilomet có trạng thái mâu thuẫn hoặc
bằng 0 chưa xác minh được để thiếu cho mô hình. Bản nguồn được giữ trong inputs
của dataset dẫn xuất. Các giá trị kilomet ước lượng trước khi chia tập không
được dùng làm đặc trưng.

`export_manifest.json` lưu hash và số dòng của các CSV.
`preparation_summary.json` lưu số lượng theo nguồn và thống kê phân tập.
Định dạng CSV là UTF-8 BOM; giá tính bằng VND, quãng đường tính bằng km.

Run đã huấn luyện: `20261211T092604_3c86b8ba`, chọn Decision Tree theo MAE
Validation. Tiền xử lý học từ Train. Test đã được chấm một lần: MAE 263,32
triệu VND, RMSE 554,36 triệu VND, R² 0,7292. Tập Test đã được xem và cần
giữ riêng khỏi việc điều chỉnh cấu hình hoặc phát triển mô hình tiếp.

Từ thư mục gốc `D:\ML\car-crawler`, chạy thử dự đoán:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261211T092604_3c86b8ba --input examples/predict_car.json
```

Các tập này là phân chia ngẫu nhiên theo nhóm từ dữ liệu đã thu thập; chưa phải
Test theo thời gian. Cần xây lại usage ledger và loại các nhóm Test được bảo vệ
trước các lượt phát triển tiếp theo. Không so trực tiếp chỉ số của run này với
run cũ trên tập Test khác nhau.
