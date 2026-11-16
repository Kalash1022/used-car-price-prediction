# Điểm tiếp tục dự án dự đoán giá xe cũ

Cập nhật: **12/11/2026, UTC+7**. **Prototype ML và rà soát nguồn/nhóm đã triển khai; 107 kiểm thử thành công.** Không còn crawler/train/CV/review đang chạy. Báo cáo mới nhất: `docs/EXPERIMENT_004.md` (dữ liệu); kết quả model ở `docs/EXPERIMENT_003.md`.

## Quyết định đã chốt

- Dự đoán **giá rao bán**, xe **đã qua sử dụng, 4–9 chỗ**. Lộ trình: `docs/lo_trinh_xay_dung_mo_hinh_ml_du_doan_gia_xe.md`.
- Tuổi xe lịch sử theo thời điểm quan sát UTC+7; dự đoán mới theo thời điểm định giá.
- ML cốt lõi tự cài Python/NumPy; MAE chính, RMSE và R² bổ sung.
- Người dùng tiếp tục thủ công bằng “tiếp tục” sau reset. Cập nhật checkpoint theo từng phần, không cần biết chính xác hạn mức.
- Đã được phép crawl thêm khi cần: **tối đa 100 URL/lượt, delay >= 2 giây**, giữ robots/retry/rate limit và dừng nếu nguồn chặn.
- Giữ raw/snapshot/dataset cũ; không tự nhân kilomet với 1.000 hoặc sửa số 0. Thiếu khác 0; xe điện có dung tích không áp dụng.
- Repo `D:\ML\car-crawler`; Python `.venv\Scripts\python.exe` (3.11). NumPy 2.4.6, Matplotlib 3.11.2; khóa ở requirements-ml.lock.txt.
- **Test 001 (77 mẫu) và Test 003 (100 mẫu) đều đã được xem.** Không shuffle lại rồi gọi là Test chưa xem; các phát triển tiếp cần Test độc lập mới theo nhóm/nguồn đã thấy.

## Artifact chính

| Loại | ID | Trạng thái |
| --- | --- | --- |
| Dataset nguồn mới nhất | `used-cars-v1-93934f6496a9f9a6` | 927 quan sát -> 647 mẫu hợp lệ, 280 bị loại |
| Dataset development mới | **`used-cars-v1-d9a04e742f3b0dc5`** | **469 mẫu**, loại 177 nhóm Test và 1 ứng viên liên quan; 458 dòng loại tổng cộng |
| Ledger nhóm | `usage-a06cb1c1c6038f57` | 888 nhóm qua 15 dataset lúc dựng; 177 nhóm Test được bảo vệ |
| Rà soát tin | `listings-9536fa962b2bde91` | 647 HTML khớp, 461 dealer xác nhận/186 thiếu, 2 cặp nghi vấn |
| Dataset nguồn development | `used-cars-v1-12e09571ff2a2684` | 513 mẫu, split cũ 359/77/77; refit chỉ dùng 436 Train+Validation |
| Model refit mới | **`refit_20261112T014726_ec981a7e`** | Tree depth 8/leaf 2, fit 436 mẫu; 3 model cùng preprocessing đã lưu; Test mới đã đánh giá |
| CV chọn cấu hình | `cv_20261111T235751_fc76964f` | 5 fold, 9 cấu hình, n=436; chọn Tree depth 8/leaf 2 bằng pooled OOF MAE |
| Chính sách Test mới | `policy_20261112T014009_84984384` | Chốt 08:40:09 UTC+7 trước crawl; loại 695 nhóm đã thấy trong 734 quan sát cũ |
| Test mới | **`holdout_20261112T015107_ae2f3637`** | 100 nhóm đầu theo policy, không chồng nhóm đã thấy; đã đánh giá/cache |
| Audit mới | `audit_20261112T015638_9ebb0a0d` | 50/50 cờ km thấp khớp raw+HTML, 42 mẫu 0 Km; chưa xác minh kilomet thực tế |
| Run 001 lịch sử | `20261111T191159_77defbee` | Random Forest, Test cũ đã đánh giá đúng một lần; giữ nguyên |

- Dataset ở `data/ml/<dataset_id>/`; model ở `saved_models/<run_id>/bundle.json`; manifest/training_ids/predictions/evaluation ở `experiments/<run_id>/`.
- Chính sách/Test ở `data/holdouts/<policy_id hoặc holdout_id>/`; audit ở `data/audits/<audit_id>/`, có chứng cứ đã sao chép/hash.
- Báo cáo: docs/EXPERIMENT_001.md, EXPERIMENT_002.md, **EXPERIMENT_003.md**. Hướng dẫn: docs/ML_DATA.md, ML_TRAINING.md, ML_CV.md, **ML_REFIT.md**.
- Rà soát dữ liệu mới nhất: **docs/EXPERIMENT_004.md**; lệnh ledger/review/development/guard: **docs/ML_REVIEW.md**.
- ID dùng UTC; ngày thực hiện ở đây theo UTC+7.

## Đã triển khai

- Crawler schema v2 thêm condition/seats/engine_capacity_l/trim; xử lý lại raw cũ, chỉ gán seller_type khi có bằng chứng.
- Sửa phân trang Bonbanh theo base URL cùng host; chặn final URL ngoài scope, giữ cơ chế dừng HTTP/challenge.
- prepare-data/quality: scope used/4–9 chỗ, latest eligible observation theo source/listing_id, first_seen, lý do loại, cờ/đơn vị và archive/hash input.
- Group holdout 70/15/15 seed 42; median/missing flags/scaler/one-hot fit Train, phân biệt rare/unknown/missing.
- Hai baseline trung vị (nhóm tối thiểu 20, fallback hãng rồi toàn Train), Linear Regression Batch GD, CART, Random Forest và metric tự cài.
- Train/evaluate/predict, save-load/hash/phiên bản/cấu hình; EDA/loss/chẩn đoán PNG.
- cross-validate/verify-cv: 436 Train+Validation cũ, loại 77 Test cũ; fit preprocessing/model mới từng fold; OOF/metric/model/hash và lựa chọn pooled MAE.
- audit-data/verify-audit: đối chiếu km thấp bằng raw và HTML cùng ID/URL/thời điểm, lưu chứng cứ riêng; không tự sửa dữ liệu.
- **refit/verify-refit**: lấy đúng ứng viên đã chọn từ CV, fit mới trên development, lưu model+hai baseline, preprocessing/training IDs/hash/provenance; giữ Test cũ ngoài fit.
- **freeze-holdout/holdout-status/build-holdout/verify-holdout**: chốt trước crawl, loại mọi nhóm đã thấy kể cả tin bị loại; chỉ chọn sau cutoff, theo thời gian/observation_id, không dùng giá/sai số để chọn.
- **evaluate-holdout**: kiểm tra candidate/policy/hash/nhóm, đóng băng binding trước scoring, ghi kết quả/fingerprint; lần gọi lại đọc cache, từ chối thay Test hoặc kết quả hỏng.
- predict đọc được bundle run cũ và bundle refit mới. Script `python -m scripts.report_holdout` dựng lại dự đoán/PNG/nhóm giá từ model đã lưu, chỉ chẩn đoán, không fit/tuning.
- build-usage/verify-usage/check-usage: snapshot vai trò theo group_id qua dataset/run/CV/refit/policy/Test, bảo vệ cả Test đã dành riêng và đã xem; kết quả ghi trước metadata vẫn tính đã xem. Từ chối ledger cũ khi registry run/Test thay đổi.
- review-listings/verify-listings: đối chiếu seller/gallery từ HTML khớp metadata, sao chép/hash chứng cứ; tìm ứng viên theo ảnh hoặc cùng uploader/thông số/km dương, không dùng giá hoặc tự gộp xe.
- prepare-development: đóng phiên bản tập con cùng lý do loại Test/ứng viên nối với Test. train bắt buộc --usage-id khi có ledger và kiểm tra trước fit; xem docs/ML_REVIEW.md.

## Đã kiểm tra

- **107 kiểm thử toàn bộ thành công**, gồm 90 trước và 17 ledger/review/development/guard train mới: `python -m unittest discover -s tests`.
- Regression crawler/HTTP/robots/challenge; schema/đơn vị/nhãn, thiếu/0, xe điện, ranh giới năm UTC+7, raw/archive/hash và metadata lỗi.
- Snapshot gốc 9 -> 7; loại xe mới và xe 29 chỗ. Tin 6620496 vẫn 25 Km, tuổi 3 và gắn cờ.
- Gradient sai phân hữu hạn/GD đối chiếu lstsq ở bài toán nhỏ, metric tính tay, baseline fallback, split/SSE/bootstrap/seed/PNG/save-load.
- CV Test-poisoning và fold-Validation poisoning; hai lần CV thực tế có 49 artifact giống byte (45 model+preprocessing, folds/config/metric/OOF), khôi phục 3.924 dự đoán.
- Refit: 436 mẫu, 77 Test cũ bị loại; khôi phục đúng ba model và development predictions. Poison Test cũ/mới không đổi model/preprocessing.
- Policy loại cả nhóm từng bị loại, kiểm tra cutoff/thứ tự/số mẫu/hash; Test 100 nhóm không chồng 695 nhóm đã thấy hoặc 436 nhóm fit.
- Candidate/config/hash nguồn khớp policy trước Test. Model SHA không đổi trước/sau Test; replay thực tế dùng cache ngay cả khi hàm scoring bị chặn trong phép kiểm tra.
- Kết quả Test đóng băng được khôi phục khớp đúng metric để xuất CSV/PNG, không chỉnh model hoặc chọn cấu hình lại. Đã xem biểu đồ actual/predicted và residual.
- Dataset mới 647 mẫu tái tạo lại manifest/CSV/quality giống từng byte; audit mới xác minh hash 50 mẫu, source raw/HTML đều khớp.
- Run 001, model/split và một lần đánh giá Test cũ giữ nguyên.
- pip check và git diff --check thành công; giữ CRLF gốc của README/.gitignore. Không thêm dependency.
- Bằng chứng ở `experiments/refit_20261112T014726_ec981a7e/pre_test_verification.json`, `post_test_verification.json` và evaluations/.
- Đợt 004: ledger/review đã verify, 469 hàng giữ nguyên giá trị và đúng tập nguồn trừ 178 nhóm cách ly; quality/CSV/manifest tái tạo không đổi byte. Preflight dataset development thành công; nguồn 647 bị chặn 178 khi có review, fresh-test bị chặn cả 647.
- Kiểm tra lại refit/predict/Test không scoring; model và kết quả Test SHA vẫn khớp đợt 003. Không huấn luyện model thật mới. Bằng chứng: data/reviews/verification_20261112_group_review.json.

## Kết quả và giới hạn

- **Model refit Tree**: Test mới **n=100**, MAE **268.265 triệu**, RMSE **455.345 triệu**, R² **0.7794**. Baseline nhóm MAE 551.070 triệu, global 614.730 triệu; giảm 51.32% so với nhóm trên cùng Test.
- Test có 16 hãng, 51 model, 17 năm, 11 khu vực; Hà Nội/TP.HCM chiếm **88%**. Có 12 cờ kilomet thấp; 6 bản ghi model, 33 trim và 6 khu vực chưa gặp khi fit.
- Sai số theo nhóm giá thật (chỉ chẩn đoán): dưới 500 triệu n=42/MAE100.443; 500m–1b n=33/203.086; 1b–2b n=10/263.391; >=2b n=15/884.810 triệu. R² từng nhóm giá âm; chưa đủ để khẳng định độ chính xác định giá thực tế.
- Ví dụ Vios 2019 với thời điểm 12/11/2026 UTC+7: Tree refit trả **377.571.429 VND**, tuổi 7, trim/seller_type chưa gặp. Đây là ví dụ pipeline, không phải xác nhận giá giao dịch.
- CV trước refit: Tree pooled OOF MAE 413.036 triệu/RMSE890.365/R²0.6611 trên 436 mẫu; không so trực tiếp với Test mới để kết luận mức cải thiện vì khác tập.
- Run 001: Random Forest Test cũ n=77/MAE379.834 triệu/R²0.6838. Giữ riêng như lịch sử, không chọn lại theo Test.
- Nhóm chỉ theo source/listing_id; cùng xe đăng lại dưới ID khác có thể chưa gộp. Chưa đánh giá dự báo thị trường theo thời gian dài.
- 50 cờ km thấp đã khớp nguồn nhưng **cả 50 còn cần xác minh kilomet thực tế**; không tự sửa 42 số 0.
- Đợt 004 phát hiện 2 cặp nghi vấn: Camry 7067177 (Test 001) / 7066310 (Train), Lexus 7027733 / 7028153 (đều Train). Cùng uploader/thông số/km dương, chưa có ảnh URL chung, chưa xác nhận cùng xe. **Test 001 có nguy cơ trùng xe khác ID**; giữ kết quả lịch sử với giới hạn này. Hai Camry đã biết trước cutoff Test 003 nên đều bị loại khỏi Test 003; không khẳng định đã nhận ra mọi xe đăng lại.
- Development mới có 469 mẫu (435 từ development cũ + 34 nhóm chưa dùng), 27 hãng/143 model/22 năm/20 khu vực, thiếu seller132, cờ km thấp36. Cặp Lexus còn trong development cần xử lý trước CV; chưa gọi tập này đã loại hết xe đăng lại.

## Crawler, dữ liệu và các bản lịch sử

| Snapshot | Trạng thái | Lưu ý |
| --- | --- | --- |
| 20261110_232123_763260_59e0ae | 9 tin gốc | Giữ hồi quy 9 -> 7 |
| 20261112_010517_775899_ede5eb | done100/items20 | Không resume queue trước bản sửa phân trang |
| 20261112_011153_645081_f4dfba | complete, done183/items170 | Hết queue |
| **20261112_014050_107560_45ee9f** | **paused, done800/items728/pending645/rejected0** | Queue hợp lệ để tiếp tục, hiện không chạy |

- Đợt 003 thêm hai lượt 100 URL/delay 2s: sau lượt đầu dataset `used-cars-v1-f96ef7af12f13402` có 582 mẫu/69 nhóm mới; sau lượt hai dataset nguồn 647 mẫu/134 nhóm mới đủ policy. Đợt 004 không crawl thêm.
- Test chỉ dùng 100 nhóm đầu; **34 nhóm dư chưa dùng fit/đánh giá**. Không xem chúng như Test mới theo một policy chốt sau khi chúng đã xuất hiện.
- Dataset mới: 27 hãng, 153 model, 25 năm, 24 khu vực; seller_type thiếu186, dung tích trống27 (có xe điện không áp dụng). Crawler log `data/logs/bonbanh_20261112_014050_107560_45ee9f.log`, SQLite `data/checkpoints/crawler.sqlite3`.
- Giữ dataset lịch sử 0343e65393da1f9d (9->7), c667dd5ed1352f0c (120->86), 12e09571ff2a2684 (513). Không sửa phiên bản đã đóng.
- Giữ CV lần đầu `cv_20261111T235241_fede9717` để đối chiếu và audit cũ `audit_20261111T235637_4a008407` (35 mẫu).

## Lệnh sử dụng

Chạy từ repo:

```powershell
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-refit --run-id refit_20261112T014726_ec981a7e
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-holdout --holdout-id holdout_20261112T015107_ae2f3637
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id refit_20261112T014726_ec981a7e --input examples/predict_car.json
& '.\.venv\Scripts\python.exe' -m scripts.report_holdout --run-id refit_20261112T014726_ec981a7e
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-audit --audit-id audit_20261112T015638_9ebb0a0d
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-usage --usage-id usage-a06cb1c1c6038f57
& '.\.venv\Scripts\python.exe' -m car_price_ml verify-listings --review-id listings-9536fa962b2bde91
& '.\.venv\Scripts\python.exe' -m car_price_ml check-usage --dataset-id used-cars-v1-d9a04e742f3b0dc5 --usage-id usage-a06cb1c1c6038f57 --purpose development
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests
```

Không cần mở/chấm lại Test để kiểm tra khôi phục. evaluate-holdout cùng run/Test trả cache; verify không fit hoặc scoring Test.

## Việc tiếp theo cụ thể

1. Đọc checkpoint/Git và báo cáo 004/ML_REVIEW, verify ledger/review, quality dataset development 469. Model hiện tại vẫn là refit 436 mẫu của đợt 003; không coi Test 77/100 đã xem là đánh giá chưa xem cho phiên bản sau.
2. Ưu tiên hai cặp nghi vấn, đặc biệt Lexus 7027733/7028153 còn trong development trước CV mới. Dùng chứng cứ nguồn/ảnh nếu có; khi chưa đủ chứng cứ có thể cách ly cả cặp bằng policy dẫn xuất mới. Chưa gộp group_id hoặc chọn theo giá/sai số Test. Camry 7066310 đã cách ly khỏi development mới; bản lịch sử giữ nguyên.
3. Mở rộng có chủ đích hãng/model/khu vực ít mẫu, vẫn 100 URL/lượt/delay>=2s, quality sau mỗi lượt. Queue hợp lệ 014050 còn 645 pending; ưu tiên xác định filter/seed thật từ HTML đã lưu nếu cần tăng khu vực ít mẫu. Chạy prepare-data -> build-usage -> review-listings -> prepare-development, giữ mọi policy/holdout lịch sử.
4. Phát triển trên development/CV đã kiểm soát nhóm; train cần --usage-id khi có ledger. Tập hiện tại 469 (<500), chưa huấn luyện mới do cặp Lexus còn mở. Nếu cần đánh giá mới, freeze-holdout trước thu thập để loại toàn bộ nhóm đã thấy; không reuse Test đã xem.
5. Bổ sung time split khi có lịch sử đủ rộng. API/UI chưa triển khai; CLI đã đáp ứng luồng dự đoán và nghiệm thu prototype.

## Lưu ý khôi phục

- Mã/tài liệu ở working tree, chưa commit. data/, experiments/, saved_models/ bị gitignore; artifact vẫn có cục bộ.
- Chưa có lỗi đang mở trong luồng đã nghiệm thu; các giới hạn mô hình/dữ liệu ở trên chưa được giải quyết chỉ bằng việc test pass.
- Khi bị ngắt, đối chiếu file/log thực tế, không coi việc đang dở là xong và không chạy hai crawler cùng snapshot. Ghi lỗi hoặc thay đổi chưa kiểm tra trước khi dừng.

## Kết thúc đợt 004

- Đã hoàn tất ledger, review, dataset development và guard train; 107 test thành công, kiểm tra dữ liệu thật và hash đã lưu. Không còn thao tác chạy dở hoặc lỗi kiểm thử mở.
- Snapshot ledger trước bản cuối `usage-edd2ac570ea7016f` giữ như lịch sử; dùng `usage-a06cb1c1c6038f57` cho các lệnh hiện tại. Ledger cuối quét 15 dataset; sau khi xuất development có 16 dataset nhưng không thêm nhóm, registry run/Test chưa đổi.
- Còn dang dở về dữ liệu: 2 cặp nghi vấn chưa xác nhận cùng xe, 50 kilomet cần kiểm tra thực tế, 186 seller_type vẫn thiếu có căn cứ; cặp Lexus cần xử lý trước CV mới. Không coi test pass là đã giải quyết các vấn đề này.
- Không crawl hoặc huấn luyện model thật trong đợt 004. Raw/model/Test cũ giữ nguyên; chưa tải ảnh hoặc liên hệ người bán.

## Demo để người dùng tự chạy trên Google Colab

- Đã thêm `scripts/export_colab_demo.py` và hướng dẫn `docs/COLAB.md`.
- Đã chạy exporter thành công cho `refit_20261112T014726_ec981a7e`: `D:\ML\colab-demo\colab_prediction_demo.zip` (213.443 byte, 70 file), `D:\ML\colab-demo\Colab_Predict_Demo.ipynb`.
- ZIP chứa mã Python hiện tại, requirements, input mẫu, model và metadata bắt buộc (manifest/training_ids/development_predictions); exporter kiểm tra hash trước đóng gói. Không cần clone GitHub để lấy các thay đổi ML chưa commit và artifact bị Git ignore.
- Notebook có 4 bước chính: upload ZIP/hash -> cài requirements -> sửa dictionary car -> dự đoán; ô thứ 5 tùy chọn tải kết quả JSON. Chạy CPU, không cần mount Drive. Gói chỉ dành cho inference, không kèm dataset để huấn luyện/CV/Test.
- Lệnh tái tạo: `python -m scripts.export_colab_demo --run-id refit_20261112T014726_ec981a7e`; thêm --artifact-dir nếu sau này model/experiments chuyển gốc, --destination để chọn nơi nhận gói.
- Chưa chạy notebook trên tài khoản/runtime Colab của người dùng. Không chạy thêm unit test trong phần hướng dẫn này; mốc 107 test là kết quả của đợt 004. Chưa crawl, fit hoặc chấm Test mới. Các việc dữ liệu còn mở giữ nguyên như mục Việc tiếp theo.

## Notebook dùng chung cho nhóm — đã chuẩn bị

- Yêu cầu mới: một notebook có sẵn toàn bộ mã nguồn, model và spider, người nhận bấm chạy, không upload ZIP ở mỗi runtime.
- File chính **`notebooks/Car_Crawler_Team.ipynb`**, khoảng 550 KB; bản sao tiện mở ở `D:\ML\colab-demo\Car_Crawler_Team.ipynb`. Nhúng **119 file**, gồm source crawler/ML, scripts/tools, tests/fixtures, tài liệu, requirements và model refit + metadata cần cho dự đoán.
- Có 7 ô code: khởi tạo source/dependencies -> xem file source -> input xe -> predict -> spider -> prepare-data/quality -> tùy chọn download CSV. Run all mặc định dự đoán mẫu và crawl 25 URL Bonbanh/delay2. Source Bonbanh/Chotot có thể chọn trong ô spider; tối đa100 URL/lượt/delay>=2, giữ robots/retry/rate limit/stop access control. Progress in trực tiếp, resume snapshot trong runtime; không tự lặp các lượt.
- Thêm `scripts/export_team_colab.py`, `scripts/colab_workspace.py`, `scripts/__init__.py`; exporter ZIP cũ được tách hàm collect_prediction_files để dùng chung. Không đổi thuật toán/core crawler. Workspace mới cách ly tại /content/car_crawler_team/workspace/data; model/Test lịch sử giữ nguyên.
- Tái tạo: `python -m scripts.export_team_colab --run-id refit_20261112T014726_ec981a7e`. Notebook là snapshot cố định, có fingerprint/hash, mã đầy đủ trong Files của runtime. Khi source/model đổi, export lại rồi cập nhật bản chia sẻ.
- Kiểm tra thủ công offline: parse/compile 7 ô; giải nén payload vào thư mục tạm, đối soát hash toàn bộ file, chạy predict từ source đã giải nén thành công (Vios mẫu 377.571.429 VND), CLI spider --help chạy được. Bằng chứng ở `D:\ML\colab-demo\team_notebook_check.json`. Không chạy spider mạng hoặc unit suite mới; mốc 107 test vẫn là đợt 004.
- **Chưa publish lên tài khoản Colab/Drive/GitHub và chưa thực thi runtime Colab thật.** Chủ sở hữu mở notebook trên Colab một lần, lưu vào Drive và Share link. Người nhận mở link/Run all, không cần tải ZIP hoặc model riêng. Source/model nằm trong notebook; kết quả mới trong VM riêng không tự chia sẻ và sẽ mất nếu VM bị xóa mà chưa lưu.
- Dataset/split/CV/Test lịch sử không nằm trong notebook. Nghiên cứu/huấn luyện tiếp vẫn cần quy tắc Test đã thấy và xử lý cặp Lexus mở; notebook hiện chỉ chạy prediction/crawl/quality.

## Notebook hiển thị mã nguồn trực tiếp — đã chuẩn bị

- Người dùng muốn đọc source trực quan hơn ngay trong Colab, không gọi lệnh lấy nội dung file.
- Đã thêm `scripts/export_visual_colab.py`; file khuyến nghị **`notebooks/Car_Crawler_Visual.ipynb`**, bản sao `D:\ML\colab-demo\Car_Crawler_Visual.ipynb`. **86 file Python thành ô code mở sẵn**, 193 ô tổng, khoảng 913 KB; chia chương A–H, Linear/Tree/Forest nằm gần đầu, demo ở cuối.
- Mỗi ô source dùng %%writefile ở dòng đầu; chạy ô chỉ ghi file module. Python không nằm trong payload nhúng; payload chỉ còn model/requirements/tài liệu/tệp hỗ trợ. Lưu các chỉnh sửa trong ô source vào notebook để chia sẻ; không cần gọi lệnh đọc file.
- Khi sửa: chạy lại ô source rồi ô demo tương ứng. Hàm refresh_project trong bootstrap làm mới import/cache trước demo; kiểm tra sửa source trong bản giải nén rồi nạp lại đã thành công. Sửa hàm fit không tự huấn luyện lại model; demo dự đoán vẫn dùng bundle đã lưu.
- Chia phần B thuật toán, C pipeline ML, D–E crawler/spider, F–G scripts/tests, H demo. Run all mặc định dự đoán mẫu + crawl25 URL/delay2 +quality; vẫn giới hạn100/delay>=2, không tự fit/chấm Test. Bản Team gọn cũ giữ riêng; README/docs/COLAB.md trỏ bản Visual mới.
- Tái tạo: `python -m scripts.export_visual_colab --run-id refit_20261112T014726_ec981a7e` (thêm --artifact-dir/--destination nếu cần).
- Kiểm tra thủ công offline: compile 86 body source và 6 ô code thường; đối soát hash asset/source; giải nén tệp hỗ trợ và khôi phục module từ nội dung ô source, predict thành công (Vios 377.571.429 VND), CLI spider --help thành công; sửa/nạp lại source có hiệu lực. Bằng chứng: `D:\ML\colab-demo\visual_notebook_check.json`.
- Chưa thực thi Colab thật, chạy spider mạng hoặc unit suite mới; mốc 107 test vẫn là đợt 004. Không thay đổi thuật toán/crawler/model/Test. Chưa publish Colab/Drive/GitHub; chủ sở hữu mở bản Visual mới, lưu Drive và chia sẻ lại link.
## Sửa input dự đoán ngày 2026-11-16

- Đã bỏ dấu chú thích // trước các trường mileage đến valuation_time trong examples/predict_car.json, khôi phục input Vios đầy đủ. JSON chuẩn không hỗ trợ chú thích.
- Đã chạy trực tiếp lệnh predict với refit_20261112T014726_ec981a7e và input đã sửa: exit code 0, giá rao bán ước tính 377571429 VND, tuổi xe 7 tại thời điểm định giá 2026-11-12. Cảnh báo danh mục chưa thấy: trim và seller_type.
- Không chạy unit suite, crawl, huấn luyện hoặc chấm Test trong phần sửa này. Không có lỗi cú pháp input còn mở; các việc dữ liệu và mô hình còn dang dở trong checkpoint trước vẫn giữ nguyên.

## Xuất CSV theo phân chia đã lưu — 2026-11-16

- Theo yêu cầu người dùng, đã xuất `train.csv` (359 dòng), `validation.csv` (77 dòng), `test.csv` (77 dòng) vào `data/splits/group-8eb26227aada1c0f/`. CSV UTF-8 BOM để mở tiếng Việt trong Excel; giữ nguyên các cột, giá trị và thứ tự ID của từng tập trong `experiments/20261111T191159_77defbee/splits.json`.
- Nguồn là `data/ml/used-cars-v1-12e09571ff2a2684/observations.csv` (513 mẫu). Đây là phân chia lịch sử của thực nghiệm 001; model refit hiện tại vẫn dùng 436 mẫu, Test mới 100 mẫu vẫn ở `data/holdouts/holdout_20261112T015107_ae2f3637/observations.csv`.
- Đã thêm `scripts/export_split_csv.py`. Lệnh tái tạo từ repo: `.\.venv\Scripts\python.exe -m scripts.export_split_csv`; có `--split`, `--data-dir`, `--output-dir` khi cần. Không ghi đè bản xuất có nội dung khác.
- Đã chạy exporter thành công (exit 0): kiểm tra hash manifest/dataset/input lưu trữ, fingerprint khớp split; đủ 513 ID, các tập không chồng observation_id hoặc group_id; đọc lại CSV khớp toàn bộ dòng nguồn theo phân chia. Manifest/hash và số mẫu nằm ở `export_manifest.json` trong thư mục xuất.
- Không chạy unit suite, crawl, fit hoặc scoring Test. Không thay đổi split/dataset/model lịch sử; không còn thao tác xuất đang chạy. Các vấn đề dữ liệu còn mở và bước tiếp theo trong checkpoint trước giữ nguyên.

## Chuẩn bị đưa dự án lên GitHub — 2026-11-16

- Người dùng đã yêu cầu commit/push source, đổi tên repo và cập nhật README cài/chạy. Tên chọn: `used-car-price-prediction`, chủ sở hữu `Kalash1022`; giữ nguyên chế độ private của repository ID 1445252250. Đã kiểm tra tài khoản Git lưu trên máy có quyền admin/push và tên đích còn trống.
- README mới mô tả toàn bộ pipeline, cài Windows/Linux/macOS, Colab, crawl giới hạn100 URL/delay2, prepare/quality/split/train/evaluate/predict, xuất CSV, dữ liệu/model có hoặc không có trong bản clone và giới hạn thực nghiệm. docs/COLAB.md chuyển hướng dẫn sang repository mới.
- Thêm `scripts/restore_demo_model.py`: đọc literal payload của notebook Visual bằng AST, kiểm tra hash, chỉ khôi phục bundle + metadata inference; không chạy code notebook hoặc thay source đang clone. Đã chạy khôi phục 4 file thành công vào `D:\ML\github-demo-check` (thư mục độc lập).
- Tại thời điểm bắt đầu mục này chưa rename/commit/push. Các bước còn lại: cập nhật notebook snapshot, rà file chuẩn bị commit, đổi tên repo qua GitHub API, cập nhật origin, commit/push main và đối chiếu SHA trên remote. Không chạy unit suite hoặc thu thập/huấn luyện/chấm Test mới trong phần phát hành này.
- Đã tạo lại notebook Team (122 file nhúng) và Visual (88 file Python mở sẵn, 197 ô). Snapshot notebook được đóng trước phần ghi nhận phát hành cuối, không tự cập nhật khi checkpoint thay đổi.
- Đã kiểm tra từ bản source sạch xuất bằng git checkout-index tại `D:\ML\github-source-check` (không có data hoặc artifact cũ): restore_demo_model khôi phục 4 file, CLI predict trả 377571429 VND/tuổi7. Dùng Python/venv có sẵn; chưa cài lại dependency trong môi trường hoàn toàn mới, chưa chạy Colab thật hoặc unit suite.
- GitHub API đã đổi tên thành công sang `https://github.com/Kalash1022/used-car-price-prediction`, cùng repository ID 1445252250, nhánh main, giữ private. Bước còn lại tại thời điểm ghi: cập nhật origin và commit/push, đối chiếu remote; không đổi tên thư mục `D:\ML\car-crawler` để giữ workspace IDE hiện tại.

### GitHub đã cập nhật thành công

- Đã commit/push toàn bộ source ML/crawler, notebook và tài liệu: `4bab09dbdd8115f02d450073656d21e1dccaa72a` trên main. git ls-remote xác nhận SHA remote trùng commit cục bộ; GitHub API xác nhận tên mới và repository ID không đổi. origin fetch/push hiện là `https://github.com/Kalash1022/used-car-price-prediction.git`.
- README và docs/COLAB.md đã lên GitHub, có link Colab và hướng dẫn clone/cài/khôi phục model/chạy; repository vẫn private. Raw/dataset/SQLite/log, toàn bộ experiments và saved_models cục bộ không được commit; notebook nhúng model cùng metadata inference đã được đưa lên.
- git diff --cached --check sạch trước commit; working tree sạch sau lần push source. Phần ghi nhận kết quả này được lưu bằng commit tài liệu tiếp theo. Không còn thao tác phát triển đang dở; không chạy lại unit suite hoặc Colab thật. Công việc dữ liệu/nhóm nghi trùng/Test tiếp theo vẫn theo mục Việc tiếp theo cụ thể.
