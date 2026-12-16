# Báo cáo cuối kỳ Nhóm 23

Hai file nộp bài:

- `Group23_Baocao.pdf`: **22 trang A4**, giới hạn 25 trang.
- `Group23_Slide.pdf`: **15 slide 16:9**, giới hạn 15 slide.
- `Group23_ThuyetTrinh.md`: lời trình bày theo slide, tổng thời lượng dự kiến **600 giây**; có câu hỏi ôn tập.

Trang bìa báo cáo dùng bố cục tham khảo từ mẫu HUST do nhóm cung cấp; `hust_logo.png` lấy từ website chính thức: https://hust.edu.vn/uploads/sys/logo-dhbk-1-02_130_191.png. Slide sử dụng hình nền trích từ mẫu đỏ 16:9 do HUST công bố tại https://hust.edu.vn/vi/he-thong-nhan-dien-thuong-hieu/He-thong-NDTH/hust-powerpoint-template.html. Mẫu gốc lưu tại `HUST_PPT_TEMPLATE_2026_RED_16x9.pptx`, hai hình dùng trong slide nằm ở `hust_template_assets/`. Theo yêu cầu của nhóm, bìa không có mục giảng viên hướng dẫn. Không suy đoán tên viện hoặc khoa từ ảnh mẫu.

Đề tài và năm thành viên giữ theo báo cáo tiến độ. Nội dung lấy từ mã nguồn, manifest, split, metric và dự đoán đã lưu; không huấn luyện hoặc chấm Test trong lần dựng báo cáo. Bảng chính dùng cùng 32.564 Train/4.496 Validation. Các giới hạn Test hồi cứu, Validation dùng nhiều lần, thiếu dữ liệu, kilomet cực đoan và trạng thái model triển khai được ghi rõ.

## Liên kết trong tài liệu

- Notebook nhóm trong báo cáo và slide: [Google Colab](https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing).
- Mã nguồn và dữ liệu trong báo cáo và slide: [GitHub, nhánh full-project-data-20261213](https://github.com/Kalash1022/used-car-price-prediction/tree/full-project-data-20261213).
- Kết quả thực nghiệm: [nhánh full-project-data-20261213](https://github.com/Kalash1022/used-car-price-prediction/tree/full-project-data-20261213/reports).

Đây là liên kết nhóm cung cấp và remote repository hiện tại. Chưa xác minh được quyền xem từ tài khoản giảng viên; notebook Drive không tự đồng bộ với mã local/Git. Cần mở thử các liên kết bằng tài khoản người nhận hoặc cửa sổ riêng tư và cấp quyền phù hợp trước khi nộp. Báo cáo PDF có liên kết đến notebook Colab, mã nguồn và kết quả trên GitHub.

## Chỉnh sửa và tái lập

Sửa nội dung ở `Group23_Baocao.tex` và `Group23_Slide.tex`. Báo cáo dùng Times New Roman 12 pt; hình riêng cho báo cáo nằm trong `figures_report_times/`, hình cho slide nằm trong `figures/`. Biểu đồ MAE và sai số theo nhóm giá cho tất cả mô hình được dựng bằng `build_slide_visuals.py` từ `validation_error_by_price.json`. Không huấn luyện mô hình hoặc chấm Test khi dựng slide. `report_evidence.json` lưu số liệu và hash nguồn; `evidence_results.json` là bản rà soát artifact. Không dùng các hình/bảng để khẳng định đã có Test độc lập cho Forest 51 cây/depth 60.

Chạy từ gốc repository trong PowerShell, cần Python môi trường ML, XeLaTeX/TeX Live, font Times New Roman và Arial, cùng Poppler (`pdfinfo`, `pdftotext`):

```powershell
& '.\.venv\Scripts\python.exe' reports\final\build_documents.py
```

Script dựng figure, biên dịch mỗi PDF hai lần, kiểm tra số trang, thông tin nhóm, số liệu chính, hyperlink, thiếu ký tự và tràn khung; kết quả ở `verification.json`. `previews/` và file trung gian không cần nộp.

Bảng MAE theo nhóm giá của báo cáo được tạo bằng `analyze_validation_bands.py`; chi tiết lưu ở `validation_error_by_price.json` và `validation_error_by_price.tex`. Tập tin `verification.json` phản ánh lần kiểm tra trước đó và chưa được cập nhật cho các bản tài liệu sửa mới.

Chỉ kiểm tra lại tài liệu có sẵn:

```powershell
& '.\.venv\Scripts\python.exe' reports\final\verify_documents.py
```

Thư mục `reports/final/` trên nhánh `full-project-data-20261213` lưu bộ báo cáo cuối kỳ, bản nguồn và bằng chứng kiểm tra. Sau khi chỉnh sửa trên máy, cần commit/push để cập nhật bản chia sẻ; các file trung gian nằm trong `.gitignore` không cần tải lên.
