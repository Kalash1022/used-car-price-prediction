# Báo cáo cuối kỳ Nhóm 23

Hai file nộp bài:

- `Group23_Baocao.pdf`: **21 trang A4**, giới hạn 25 trang.
- `Group23_Slide.pdf`: **14 slide 16:9**, giới hạn 15 slide.
- `Group23_ThuyetTrinh.md`: lời trình bày theo slide, tổng thời lượng dự kiến **600 giây**; có câu hỏi ôn tập.

Đề tài và năm thành viên giữ theo báo cáo tiến độ. Nội dung lấy từ mã nguồn, manifest, split, metric và dự đoán đã lưu; không huấn luyện hoặc chấm Test trong lần dựng báo cáo. Bảng chính dùng cùng 32.564 Train/4.496 Validation. Các giới hạn Test hồi cứu, Validation dùng nhiều lần, thiếu dữ liệu, kilomet cực đoan và trạng thái model triển khai được ghi rõ.

## Liên kết trong tài liệu

- Mã nguồn/notebook nhóm: [Google Colab](https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing).
- Kết quả thực nghiệm: [nhánh full-project-data-20261213](https://github.com/Kalash1022/used-car-price-prediction/tree/full-project-data-20261213/reports).

Đây là liên kết nhóm cung cấp và remote repository hiện tại. Chưa xác minh được quyền xem từ tài khoản giảng viên; notebook Drive không tự đồng bộ với mã local/Git. Cần mở thử các liên kết bằng tài khoản người nhận hoặc cửa sổ riêng tư và cấp quyền phù hợp trước khi nộp. Báo cáo PDF đã được kiểm tra có annotation hyperlink cho cả hai liên kết.

## Chỉnh sửa và tái lập

Sửa nội dung ở `Group23_Baocao.tex` và `Group23_Slide.tex`. Biểu đồ và số chẩn đoán được dựng bằng `build_assets.py`, không fit model hay scoring Test. `report_evidence.json` lưu số liệu và hash nguồn; `evidence_results.json` là bản rà soát artifact. Không dùng các hình/bảng để khẳng định đã có Test độc lập cho Forest 51 cây/depth 60.

Chạy từ gốc repository trong PowerShell, cần Python môi trường ML, XeLaTeX/TeX Live, font Arial và Poppler (`pdfinfo`, `pdftotext`):

```powershell
& '.\.venv\Scripts\python.exe' reports\final\build_documents.py
```

Script dựng figure, biên dịch mỗi PDF hai lần, kiểm tra số trang, thông tin nhóm, số liệu chính, hyperlink, thiếu ký tự và tràn khung; kết quả ở `verification.json`. `previews/` và file trung gian không cần nộp.

Chỉ kiểm tra lại tài liệu có sẵn:

```powershell
& '.\.venv\Scripts\python.exe' reports\final\verify_documents.py
```

Thư mục `reports/final/` trên nhánh `full-project-data-20261213` lưu bộ báo cáo cuối kỳ, bản nguồn và bằng chứng kiểm tra. Sau khi chỉnh sửa trên máy, cần commit/push để cập nhật bản chia sẻ; các file trung gian nằm trong `.gitignore` không cần tải lên.
