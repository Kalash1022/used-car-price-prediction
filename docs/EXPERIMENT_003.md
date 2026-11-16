# Refit ứng viên CV và Test theo chính sách chốt trước thu thập

Ngày thực hiện: **12/11/2026, UTC+7**.

| Artifact | ID |
| --- | --- |
| CV chọn cấu hình | `cv_20261111T235751_fc76964f` |
| Refit model | **`refit_20261112T014726_ec981a7e`** |
| Chính sách Test | `policy_20261112T014009_84984384` |
| Test mới | **`holdout_20261112T015107_ae2f3637`** |
| Dataset nguồn development | `used-cars-v1-12e09571ff2a2684` |
| Dataset sau hai lượt crawl mới | `used-cars-v1-93934f6496a9f9a6` |

Các ID dùng UTC. Artifact cũ được giữ lại; báo cáo này mô tả một run mới.

## 1. Cấu hình và refit

Ứng viên được lấy trực tiếp từ CV đã lưu: **Decision Tree, max_depth=8, min_samples_leaf=2, min_samples_split=2, xét toàn bộ feature, seed 42**. Không chọn lại cấu hình bằng Test mới.

Model và preprocessing được fit lại trên **436 mẫu Train+Validation nguồn**; **77 mẫu Test cũ vẫn bị loại**. Median/scaler/vocabulary được học mới trên đúng 436 mẫu này. Lưu model được chọn cùng hai baseline trung vị fit trên cùng development; baseline nhóm dùng ít nhất 20 mẫu và fallback hãng rồi toàn bộ development.

Bundle/model/training IDs/cấu hình được ghi hash. Model refit chỉ đọc dataset development đã đóng phiên bản, không đọc giá hoặc feature từ dataset mới thu thập. Các phép thử thay đổi Test cũ và Test mới xác nhận chúng không ảnh hưởng phần fit.

## 2. Chính sách Test và thu thập

Chính sách được lưu lúc **08:40:09 UTC+7**, trước lượt crawl mới, với các điều kiện cố định:

- Loại **695 nhóm source/listing_id đã thấy** trong 734 quan sát cũ, gồm cả các tin từng bị loại khỏi tập ML.
- Chỉ Bonbanh, cùng quy tắc chuẩn bị dữ liệu, xe used 4–9 chỗ và giá/năm/đơn vị hợp lệ.
- Thời điểm quan sát phải sau lúc chốt chính sách.
- Lấy đúng **100 nhóm đầu tiên** theo crawl_time rồi observation_id; không chọn bằng giá hoặc sai số model.
- Cố định CV/candidate/cấu hình để evaluator từ chối model không khớp.

Đã chạy **hai lượt, mỗi lượt tối đa 100 URL, delay 2 giây**. Snapshot `20261112_014050_107560_45ee9f` dừng ở done=800, items=728, pending=645, rejected=0. Không có crawler còn chạy.

Dataset sau thu thập có **927 quan sát -> 647 mẫu hợp lệ**, 280 bị loại; có **134 nhóm mới** đủ chính sách. Test lấy 100 nhóm đầu; 34 nhóm còn lại không tham gia đánh giá hoặc chọn lại mẫu.

Thời điểm quan sát 100 mẫu Test: khoảng **08:41:36–08:47:49 UTC+7**. Đã kiểm tra không chồng với 695 nhóm đã thấy và 436 nhóm dùng fit. Tính độc lập ở đây theo source/listing_id; cùng xe đăng lại dưới ID khác có thể chưa được phát hiện. Đây chưa phải đánh giá dự báo thị trường theo thời gian dài.

## 3. Kết quả Test cố định

Test được đánh giá lúc **08:51:30 UTC+7**, sau kiểm tra policy/hash/nhóm. Mỗi model có **100 mẫu**. MAE và RMSE tính bằng **triệu đồng**.

| Model | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| **Decision Tree đã chọn bằng CV** | **268,265** | **455,345** | **0,7794** |
| Trung vị theo nhóm | 551,070 | 906,160 | 0,1265 |
| Trung vị toàn development | 614,730 | 1.011,546 | -0,0885 |

Decision Tree giảm MAE **51,32% so với baseline theo nhóm trên cùng Test này**. Không so trực tiếp MAE này với Test 77 mẫu của thực nghiệm 001 để kết luận mức cải thiện, vì hai tập có dữ liệu/phân bố khác nhau.

Không thay model, tham số hoặc preprocessing sau khi xem Test. Kết quả đóng băng cùng fingerprint; gọi evaluator lại đọc cache, không chấm lại Test hoặc chọn lại model.

## 4. Độ phủ và chẩn đoán

Test có **16 hãng, 51 model, 17 năm sản xuất, 11 khu vực**. Hà Nội 54 mẫu và TP.HCM 34 mẫu, tổng **88%**; những khu vực khác thường chỉ 1–3 mẫu. Nhiên liệu: xăng 73, dầu 20, hybrid 5 và điện 2. Chưa đủ bằng chứng cho các nhóm hiếm hoặc toàn thị trường.

Dataset 647 mẫu có 27 hãng, 153 model, 25 năm và 24 khu vực; seller_type thiếu 186 mẫu. Audit mới `audit_20261112T015638_9ebb0a0d` đối chiếu **50/50 cờ kilomet thấp khớp raw và HTML**, trong đó 42 mẫu ghi 0. Tất cả vẫn cần xác minh kilomet thực tế; không tự sửa hoặc loại. [Chứng cứ audit](../data/audits/audit_20261112T015638_9ebb0a0d/report.md).

So với dữ liệu fit, có 6 bản ghi mang model chưa gặp, 33 bản ghi có trim chưa gặp và 6 bản ghi có khu vực chưa gặp. Preprocessing dùng trạng thái UNKNOWN đã lưu, không học lại từ Test. Test có **12 cờ kilomet thấp**, giữ nguyên giá trị nguồn.

Phân tích mô tả theo giá rao bán thật, không dùng làm feature hoặc chọn cấu hình:

| Phân khúc giá thật | Số mẫu | MAE (triệu đồng) |
| --- | ---: | ---: |
| Dưới 500 triệu | 42 | 100,443 |
| 500 triệu đến dưới 1 tỷ | 33 | 203,086 |
| 1 tỷ đến dưới 2 tỷ | 10 | 263,391 |
| Từ 2 tỷ | 15 | 884,810 |

Sai số còn lớn, đặc biệt ở nhóm giá cao. R² của từng nhóm giá trong phân tích này đều âm; vì vậy cần xem sai số tuyệt đối và số mẫu, không chỉ R² toàn tập. Các nhóm ít mẫu không được dùng để khẳng định độ chính xác thị trường.

Biểu đồ và CSV được dựng lại từ cùng model đã lưu, đối chiếu metric khớp chính xác với kết quả Test đóng băng; đây chỉ là chẩn đoán sau đánh giá, không fit hoặc tuning.

- [Actual/predicted và residual](../experiments/refit_20261112T014726_ec981a7e/diagnostics/test_diagnostics.png).
- [So sánh MAE](../experiments/refit_20261112T014726_ec981a7e/diagnostics/test_mae.png).
- [Dự đoán từng mẫu](../experiments/refit_20261112T014726_ec981a7e/diagnostics/test_predictions.csv), [phân tích theo nhóm giá/nhãn chưa gặp](../experiments/refit_20261112T014726_ec981a7e/diagnostics/analysis.json).

## 5. Kiểm tra kỹ thuật

- **90 kiểm thử toàn bộ thành công**, gồm 9 kiểm thử refit/policy/holdout mới.
- Khôi phục đúng model/preprocessing trên 436 mẫu development và ba model đã lưu; không chồng 77 Test cũ.
- Policy loại cả tin cũ từng nằm trong excluded, kiểm tra cutoff/thứ tự chọn/số mẫu và hash.
- Thay đổi Test cũ hoặc giá/brand/km của Test mới không làm thay đổi model refit hoặc preprocessing.
- Policy từ CV khác, bundle bị sửa và kết quả bị sửa bị từ chối.
- Replay cùng run/holdout trả kết quả đã lưu ngay cả khi hàm chấm điểm bị chặn trong phép kiểm tra; SHA kết quả không đổi.
- Model SHA trước/sau Test không đổi. Run Random Forest cũ và lần đánh giá Test cũ giữ nguyên.

Bằng chứng: [trước Test](../experiments/refit_20261112T014726_ec981a7e/pre_test_verification.json), [sau Test](../experiments/refit_20261112T014726_ec981a7e/post_test_verification.json), [chính sách đánh giá](../experiments/refit_20261112T014726_ec981a7e/evaluations/frozen_policy.json), [kết quả Test đóng băng](../experiments/refit_20261112T014726_ec981a7e/evaluations/independent_test.json).

## 6. Sử dụng và tái tạo

Chạy từ thư mục repo:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-refit --run-id refit_20261112T014726_ec981a7e
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-holdout --holdout-id holdout_20261112T015107_ae2f3637
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id refit_20261112T014726_ec981a7e --input examples/predict_car.json
& '.\.venv\Scripts\python.exe' -m scripts.report_holdout --run-id refit_20261112T014726_ec981a7e
```

Ví dụ Vios 2019 trả **377.571.429 VND**, tuổi 7 tại `2026-11-12T00:00:00+07:00`, kèm cảnh báo trim/seller_type chưa gặp. Đây là ví dụ sử dụng pipeline, không phải xác nhận giá giao dịch chiếc xe.

Quy trình refit/chốt policy/crawl/build/evaluate: [ML_REFIT.md](ML_REFIT.md). Model nằm ở `saved_models/refit_20261112T014726_ec981a7e/bundle.json`, training IDs và manifest trong `experiments/<run_id>/`; policy/Test trong `data/holdouts/`. Các thư mục artifact bị gitignore và được giữ cục bộ.

## 7. Giới hạn và việc tiếp theo

Đã có prototype hoàn chỉnh từ raw đến CV/refit/Test mới/predict. Chưa có API/UI hoặc chứng minh đủ độ chính xác dùng định giá thực tế. Dữ liệu chủ yếu từ hai thành phố và một nguồn; còn kilomet đáng ngờ, category hiếm và xe đăng lại dưới ID khác.

Test 100 mẫu này đã được xem. Các thay đổi mô hình tiếp theo cần được phát triển/tuning trên dữ liệu phát triển và đánh giá bằng Test độc lập mới, không coi Test đã xem là holdout chưa xem. Tiếp tục chất lượng/độ phủ, nhận diện xe đăng lại khi có bằng chứng và đánh giá thời gian khi có lịch sử đủ rộng.
