# Chạy và chia sẻ dự án trên Google Colab

## Bản trực quan — đọc và sửa code ngay trong notebook

File nên dùng: **`notebooks/Car_Crawler_Visual.ipynb`**.

Mỗi file Python hiện thành một ô code mở sẵn, có tên file và chia theo chương. Dùng **Table of contents** bên trái để nhảy tới phần cần đọc:

| Phần | Nội dung |
| --- | --- |
| A | Cài thư viện và chuẩn bị model/tệp hỗ trợ |
| B | Linear Regression, Decision Tree, Random Forest, baseline, preprocessing, metric |
| C | Dataset, split, huấn luyện, CV, refit, đánh giá và dự đoán |
| D–E | Spider Bonbanh/Chotot, parser, engine, pipeline và checkpoint |
| F–G | Scripts, công cụ, package và mã kiểm thử |
| H | Các ô demo: nhập xe, dự đoán, crawl, quality, tải CSV |

### Cách mở và chạy

1. Mở [notebook từ GitHub trên Colab](https://colab.research.google.com/github/Kalash1022/used-car-price-prediction/blob/main/notebooks/Car_Crawler_Visual.ipynb). Repo riêng tư cần quyền truy cập; nếu không mở trực tiếp được, tải notebook từ repo rồi chọn File → Upload notebook. Lưu vào Drive và Share link cho nhóm như bình thường.
2. Lần đầu chọn runtime Python 3/CPU và **Runtime → Run all**. Các ô B–G ghi các file module; phần H mới thực thi demo. Mặc định demo dự đoán mẫu, crawl 25 URL Bonbanh với delay 2 giây rồi xuất quality.
3. Muốn đọc code, mở thẳng chương B–G và cuộn tới file. Linear Regression/Tree/Forest được đặt gần đầu notebook; không cần nhập đường dẫn hoặc gọi lệnh đọc file.
4. Muốn sửa code, sửa ngay trong ô source, bấm ▶ ô đó, rồi chạy lại ô demo tương ứng ở H. Các ô demo nạp lại module để nhận thay đổi. Lưu notebook vào Drive để giữ code đã sửa và chia sẻ phiên bản đó.

Dòng `%%writefile` đầu ô ghi phần Python bên dưới thành đúng module của dự án. Nó không chạy các lệnh crawl/huấn luyện hoặc test trong nội dung file; các thao tác đó có ô/lệnh riêng. Đây là cơ chế [writefile của IPython](https://ipython.readthedocs.io/en/stable/interactive/magics.html#cellmagic-writefile).

Source Python hiển thị trực tiếp; phần nhúng ở ô A chỉ còn model, requirements, tài liệu và tệp hỗ trợ. Giữ nguyên dòng `%%writefile`/đường dẫn của ô source để các import hoạt động đúng. Sửa riêng trong Files chỉ thay bản runtime; sửa ở ô code mới được lưu trong notebook. Sửa hàm fit chỉ có tác dụng khi huấn luyện lại; H2 hiện dùng model đã lưu.

Notebook trực quan giữ nguyên giới hạn crawl 100 URL/lượt/delay>=2 giây, cơ chế dừng nguồn và workspace riêng như bản gọn bên dưới. Mã huấn luyện/đánh giá có thể đọc trực tiếp trong C; phần H hiện vẫn chỉ chạy prediction/crawl/quality, chưa có ô huấn luyện/đánh giá.

### Tạo lại bản trực quan

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.export_visual_colab --run-id refit_20261112T014726_ec981a7e
```

Có thể thêm `--artifact-dir` hoặc `--destination` như exporter bản gọn. Bản sao tiện mở nằm ở `D:\ML\colab-demo\Car_Crawler_Visual.ipynb` khi được chuẩn bị trong phiên làm việc. Chọn bản Visual mới khi mở/chia sẻ; notebook Team đã tải lên trước đó không tự đổi giao diện.

## Bản gọn trước đây — source trong tệp nhúng

File chính: **`notebooks/Car_Crawler_Team.ipynb`**.

Notebook nhúng toàn bộ source crawler/ML, scripts/tools, tests/fixtures, tài liệu, requirements và model refit đã lưu. Ô khởi tạo tự khôi phục các file vào `/content/car_crawler_team`, kiểm tra hash và cài thư viện. Người nhận link không phải upload ZIP, clone repo hoặc lấy model riêng.

### Người sở hữu notebook làm một lần

1. Mở [Colab](https://colab.research.google.com/), chọn **File → Upload notebook**, chọn `D:\ML\car-crawler\notebooks\Car_Crawler_Team.ipynb`.
2. Lưu bản notebook vào Google Drive, bấm **Share**, chọn người trong nhóm và gửi link. Chia sẻ notebook có kèm source/model nằm bên trong file notebook.
3. Mỗi thành viên mở link bằng tài khoản của mình, kết nối runtime Python 3/CPU và chạy. Có thể lưu bản sao vào Drive để sửa thông tin/thử nghiệm riêng.

Đây là thao tác đưa notebook lên tài khoản Google của chủ sở hữu lần đầu. Notebook cũng nằm trong repository GitHub; chưa tự tạo link chia sẻ Drive của chủ sở hữu.

### Người nhận chỉ mở link và chạy

Chọn **Runtime → Run all** để chạy toàn bộ ví dụ mặc định:

| Ô | Thao tác |
| --- | --- |
| 1 | Khôi phục mã/model nhúng và cài requirements trên CPU |
| 2 | Xem source trong notebook; có thể mở thư mục Files bên trái |
| 3–4 | Nhập thông tin xe và dự đoán giá rao bán bằng model đã lưu |
| 5 | Chạy Bonbanh mặc định 25 URL, delay 2 giây; có thể chọn Chotot |
| 6 | prepare-data/quality, in số hợp lệ/loại/cờ/độ phủ và 5 mẫu đầu |
| 7 | Tùy chọn tải CSV đã lọc; mặc định không tự tải file |

Cũng có thể bấm ▶ từng ô. Muốn chỉ dự đoán, chạy ô 1 và 3–4. Muốn crawl, chạy ô 1 rồi ô 5–6. Muốn thử xe khác, sửa dictionary `car` rồi chạy lại ô 3–4.

Ô spider không cho vượt 100 URL/lượt hoặc delay dưới 2 giây. Dùng nguyên CLI, robots/retry/rate limit, ghi checkpoint và dừng nguồn của crawler. Tiến trình in trực tiếp trong output. `RESUME_LAST=True` tiếp tục snapshot đang paused/interrupted trong runtime; snapshot đã hoàn tất cần đặt False để chủ động tạo lượt mới. Khi gặp blocked/unavailable, dừng và xem log; helper không tự retry hoặc lách kiểm soát. Website có thể từ chối IP máy ảo Colab.

Các output mới nằm trong `/content/car_crawler_team/workspace/data`: raw/HTML, processed, SQLite, log và dataset ML có phiên bản. Mỗi thành viên có workspace/runtime riêng. Kết quả trong VM của một người không tự được chia sẻ qua link notebook; tải CSV cần giữ hoặc lưu dữ liệu riêng trước khi VM bị xóa.

Source ML cho baseline/GD/Tree/Forest, CV, refit, grouping/audit đều có sẵn để nhóm đọc và phát triển. Snapshot chỉ kèm model Tree refit và hai baseline cần cho inference; dataset/split/CV/Test lịch sử trên máy phát triển không được mang theo. Notebook mặc định không fit hoặc chấm lại Test. Các luật bảo vệ Test lịch sử trong PROJECT_STATE vẫn áp dụng cho nghiên cứu tiếp theo.

### Cập nhật bản dùng chung sau khi sửa source/model

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.export_team_colab --run-id refit_20261112T014726_ec981a7e
```

Lệnh tạo lại `notebooks/Car_Crawler_Team.ipynb` từ working tree thực tế, gồm cả các file source chưa commit. Có thể thêm `--artifact-dir` khi model/experiments đổi gốc và `--destination` để chọn file nhận. Sau khi export, cập nhật bản notebook đã chia sẻ. Snapshot có fingerprint trong metadata/ô đầu; các sửa đổi chỉ ở VM không tự cập nhật source đã nhúng.

Notebook được phân phối trong repository cùng source ML/crawler. Sau khi export lại, commit/push notebook để link GitHub dùng snapshot mới; bản đã lưu trong Drive không tự cập nhật.

Colab chia sẻ nội dung notebook, nhưng file/thư viện cài thêm trong VM không tự chia sẻ; do đó bản này mang theo source và tự cài khi chạy. [Colab FAQ](https://research.google.com/colaboratory/faq.html)

## Bản demo trước đây dùng ZIP riêng

Gói demo nạp model đã lưu và cho sửa thông tin xe trong notebook. Thuật toán dùng Python/NumPy trên CPU; không cần GPU. Đây là luồng dự đoán, không kèm dataset để huấn luyện/CV hoặc đánh giá lại Test.

### File đã chuẩn bị cho bản ZIP

- `D:\ML\colab-demo\Colab_Predict_Demo.ipynb`: mở bằng Colab.
- `D:\ML\colab-demo\colab_prediction_demo.zip`: tải lên khi notebook yêu cầu.

Gói chứa mã Python hiện tại, requirements, input mẫu, model và các file metadata/hash bắt buộc của đúng run đã chọn. Không đóng gói môi trường `.venv`, checkpoint/raw crawler, dataset hoặc toàn bộ lịch sử thực nghiệm. Model nguồn và Test giữ nguyên.

Sau khi clone GitHub, chạy `python -m scripts.restore_demo_model` để khôi phục model/metadata từ notebook Visual có sẵn, rồi dùng CLI predict như README. saved_models/experiments vẫn bị Git ignore; dataset và toàn bộ lịch sử thực nghiệm không được đóng gói.

### Chạy bản ZIP trên Colab

1. Vào [Google Colab](https://colab.research.google.com/), chọn **File → Upload notebook**, chọn `Colab_Predict_Demo.ipynb`.
2. Chọn runtime Python 3/CPU (Hardware accelerator: None nếu có lựa chọn).
3. Chạy ô **1** bằng nút ▶ hoặc Shift+Enter. Chọn `colab_prediction_demo.zip` trên máy khi hiện nút tải file.
4. Chạy ô **2** để cài thư viện. Notebook dùng requirements theo khoảng phiên bản, tránh ép toàn bộ phiên bản Windows vào runtime Colab. Ô này in phiên bản Python/NumPy thực tế.
5. Chạy ô **3** để đặt thông tin xe. Sau đó chạy ô **4** để dự đoán.
6. Muốn thử xe khác: sửa dictionary `car` ở ô 3, chạy lại ô 3 và ô 4. Ô 5 cho tải kết quả JSON về máy nếu cần.

Với input Toyota Vios 2019, 60.000 km, 5 chỗ, thời điểm định giá 12/11/2026 UTC+7 như ví dụ ban đầu, model Tree refit trả khoảng **377.571.429 VND**. Nếu input mẫu đã được sửa trước khi export thì notebook lấy đúng bản đang lưu; kết quả có thể khác.

`unseen_categories` chỉ ra trường có category chưa gặp khi fit. Đơn vị kilomet là km, dung tích là lít; `None` khác kilomet bằng 0. Xe cần condition=used và 4–9 chỗ. Giá trả về là ước lượng giá rao bán.

### Tạo lại gói ZIP sau khi đổi code/input/model

Chạy trong PowerShell ở repo:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.export_colab_demo --run-id refit_20261112T014726_ec981a7e
```

Nếu saved_models và experiments đã chuyển ra gốc khác, thêm `--artifact-dir D:\ML`. Có thể chọn thư mục nhận ZIP/notebook bằng `--destination`.

Gói sao chép nguyên model/metadata và kiểm tra hash các artifact bắt buộc trước khi đóng ZIP. Notebook kiểm tra hash file sau giải nén trước khi nạp model. Không cần đăng nhập Colab trong VS Code và không tự upload vào tài khoản Google.

### Lưu phiên làm việc của bản ZIP

Lưu notebook vào Google Drive hoặc tải notebook về máy. Máy ảo Colab có thời hạn; nếu runtime đã bị xóa, chạy lại từ ô 1 và tải ZIP lên lần nữa. Notebook không cần mount Drive.

Nguồn chính thức: [Colab FAQ](https://research.google.com/colaboratory/faq.html) về upload notebook, runtime và CPU/GPU; [google.colab.files](https://github.com/googlecolab/colabtools/blob/main/google/colab/files.py) về upload/download file.

Các notebook được tạo cục bộ. Chưa thực thi trên tài khoản/runtime Colab của người dùng; lỗi cài thư viện hoặc runtime cần đối chiếu phiên bản Python được in khi khởi tạo.
