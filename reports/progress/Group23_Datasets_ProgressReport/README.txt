NHÓM 23 — DỮ LIỆU KÈM BÁO CÁO TIẾN ĐỘ

Đề tài: Phân tích và dự đoán giá xe ô tô cũ.
Mã nguồn Colab:
https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing

Gói này tương ứng các bảng số liệu Bonbanh trong Group23_ProgressReport.pdf.
Các tập Chợ Tốt bổ sung sau đó không thuộc các thí nghiệm trong bản PDF này.
CSV có UTF-8 BOM để mở tiếng Việt trong Excel. Giá là VND, quãng đường là km,
dung tích là lít. Ô trống là thiếu dữ liệu, không đồng nghĩa bằng 0.
Xe thuộc phạm vi: đã qua sử dụng, 4–9 chỗ. Nhãn là giá rao bán.

DANH SÁCH TỆP
- raw/: 4 CSV nguồn đóng băng, tổng 1023 quan sát (có lặp tin qua các lượt).
- processed/bonbanh_clean_719.csv: 719 tin hợp lệ của snapshot dùng để thống kê
  độ phủ và chẩn đoán toàn mẫu trong mục 2.1, 3.3 của báo cáo.
- processed/excluded_304.csv: 304 quan sát bị loại, có cột lý do.
- initial_split/train.csv: 359 mẫu Train.
- initial_split/validation.csv: 77 mẫu Validation.
- initial_split/test.csv: 77 mẫu Test ban đầu.
- refit/development_436.csv: 436 mẫu Train + Validation ban đầu, dùng cho CV
  5 phần và fit lại model đã chọn; kế hoạch fold trong metadata/cv_folds.json.
- refit/independent_test_100.csv: 100 nhóm tin Test được chốt riêng, tương ứng
  kết quả MAE 268.265 triệu VND của model refit trong mục 3.2.
- diagnostics/other_groups_106.csv: 106 nhóm còn lại của snapshot719, đã xem
  kết quả qua chẩn đoán; không phải một Test mới chưa xem.
- metadata/: split/ID/policy và manifest gốc để đối chiếu lịch sử.
- DATA_SCHEMA.txt: tài liệu schema/đơn vị/chuẩn hóa của dự án.
- manifest.json: số dòng, vai trò và SHA256 của từng tệp trong gói.

CÁCH HIỂU CÁC TẬP
1. Ba tập initial_split có tổng513 mẫu, không chồng observation/group ID.
2. development436 = train359 + validation77, vì thế không cộng436 lần nữa
   vào513 để tính tổng số xe. Development không chứa Test77 hoặc Test100.
3. Snapshot719 có thể là quan sát mới hơn của cùng group ID so với các tập
   huấn luyện/Test đóng băng. Để đối chiếu từng thí nghiệm, dùng đúng tệp của
   thí nghiệm đó; không tự thay tất cả bằng các dòng mới nhất trong719.
4. Chia nhóm theo source/listing ID; xe đăng lại với ID khác chưa được phát
   hiện hết. Báo cáo có ghi nhận các cặp nghi trùng, không cam kết tách theo VIN.
5. Cả Test77 và Test100 đều đã xem kết quả. Không dùng để điều chỉnh mô hình
   tiếp rồi gọi đó là đánh giá Test mới. Toàn bộ719 chỉ dùng chẩn đoán gộp.
6. Gói dữ liệu để đọc, phân tích và đối chiếu báo cáo. Không bao gồm toàn bộ
   HTML/JSON response, model, môi trường hay lịch sử experiments; CLI kiểm
   tra archive đầy đủ cần các artifact tương ứng của dự án. Notebook Colab
   hiện nhúng source/model mẫu và chưa tự nạp gói này.

CÁCH GỬI GIẢNG VIÊN
Tải Group23_Datasets_ProgressReport.zip lên Google Drive và cấp quyền Người
xem cho giảng viên, gửi link cùng PDF và link Colab. Nếu Assignment cho phép
đính kèm dữ liệu, có thể nộp ZIP cùng Group23_ProgressReport.pdf.
