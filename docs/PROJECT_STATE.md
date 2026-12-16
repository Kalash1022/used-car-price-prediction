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

## Chẩn đoán giá giữ nguyên khi đổi năm/kilomet — 2026-11-16

- Người dùng đã đổi input sang Fortuner 2018/12000km; giữ nguyên thay đổi của người dùng ở examples/predict_car.json. Run refit vẫn là Decision Tree depth8, không thay model hoặc giá trả về.
- Đã chạy 18 biến thể (6 năm: 2010/2015/2018/2019/2021/2025; 3 mức km: 12000/150000/300000), đi qua prediction_record/preprocessing/model lưu. Đầu vào tuổi/km/km-năm thay đổi đúng. Với cùng năm, ba mức km cho cùng dự đoán; tuổi 6–9 về lá LLLLLRLR chứa44 mẫu, giá623113636 VND. Đường đi này không có điều kiện km; model chỉ có8 Fortuner trong436 mẫu fit.
- Đã ghi bằng chứng, bảng kết quả và nguyên nhân vào docs/PREDICTION_DIAGNOSTIC.md. Đây là tính chất dự đoán cố định từng lá và độ chi tiết hạn chế của cây hiện tại, không phải lỗi cache/đọc JSON. Năm đổi vượt ngưỡng tuổi có đổi giá (ví dụ2015:291604651;2021:1173756098 VND).
- Không chạy unit suite, crawl, fit hoặc scoring Test; không sửa source/model/input hoặc push trong phần này. Chỉ tài liệu chẩn đoán/checkpoint mới chưa commit. Hướng phát triển: xử lý nghi trùng và chất lượng/độ phủ trước CV so sánh cấu hình/model tự cài; không thêm công thức khấu hao tùy ý hoặc tuning theo Test đã xem.

## Chạy lệnh đánh giá model hiện tại — 2026-11-21

- Theo yêu cầu người dùng, đã chạy CLI `python -m car_price_ml evaluate-holdout --run-id refit_20261112T014726_ec981a7e --holdout-id holdout_20261112T015107_ae2f3637`, exit 0. Lệnh kiểm tra model/metadata, hash policy/holdout và không chồng nhóm fit/Test, sau đó trả kết quả Test 100 mẫu đã đóng băng từ 12/11; không tính điểm mới hoặc fit/tuning lại.
- Decision Tree: MAE 268.2651027358308 triệu VND, RMSE 455.34456593790094 triệu VND, R2 0.7794291788428047. Baseline toàn cục: MAE614.73/RMSE1011.5455847365456/R2-0.08852563545783743; baseline nhóm: MAE551.07/RMSE906.1595306567161/R2 0.1264715201491885.
- Đã đối chiếu SHA256 trước/sau của model bundle và independent_test.json: không đổi. Bản tóm tắt kiểm tra ở `experiments/refit_20261112T014726_ec981a7e/evaluations/recheck_20261121.json`; kết quả đầy đủ vẫn là independent_test.json cũ.
- Không chạy unit suite, crawl, huấn luyện, thay đổi input người dùng hoặc push. Đây là xác minh kết quả đánh giá lịch sử, không phải đánh giá trên dữ liệu mới ngày21/11. Các bước phát triển dữ liệu/CV mới và bảo vệ Test đã xem vẫn theo checkpoint trước; không còn lệnh đang chạy.

## Chấm toàn bộ mẫu theo yêu cầu — 2026-11-21

- Đã chạy prepare-data trên tất cả raw CSV hiện có, trả dataset `used-cars-v1-d803ce41bc150544`: 1023 quan sát nguồn, 719 mẫu hợp lệ sau lọc/loại trùng, 304 dòng bị loại; 54 cờ kilomet thấp. Các lý do loại có thể chồng nhau. Dataset này đã tồn tại từ lượt crawl trước của người dùng; không tạo snapshot crawl mới hoặc cộng lặp dataset lịch sử.
- Đã thêm/chạy `scripts/report_all_samples.py` bằng model refit hiện tại; lệnh tái tạo: `.\.venv\Scripts\python.exe -m scripts.report_all_samples --run-id refit_20261112T014726_ec981a7e --dataset-id used-cars-v1-d803ce41bc150544`. Exit0, chỉ transform/predict, không fit preprocessing/model hoặc chọn lại cấu hình.
- Báo cáo tại `experiments/refit_20261112T014726_ec981a7e/diagnostics/all_samples_used-cars-v1-d803ce41bc150544/`: report.json chứa metric cả3model và phân nhóm; predictions.csv chứa719dòng với ID, membership, thông tin xe, giá thật, dự đoán, sai số tuyệt đối model được chọn. CSV đọc lại đúng ID/thứ tự và tái tạo metric tổng khớp; model/frozen Test SHA256 trước/sau không đổi.
- Decision Tree toàn719: MAE264.1993363434344 triệu, RMSE520.299958450381 triệu, R2 0.8587411745278776. Đây là điểm chẩn đoán trên hỗn hợp gồm dữ liệu huấn luyện, không phải Test độc lập.
- Phân theo group_id đã lưu: refit_training436 (MAE201.9759797908277, RMSE350.7296313277711, R2 .9474109912068047); original_test77 (MAE367.2207822720292, RMSE625.5050115250118, R2 .6216269021489234); independent_test100 (MAE268.26510273583085, RMSE455.34456593790094, R2 .7794291788428047); other_groups106 (MAE441.46495409055785, RMSE922.2021770202768, R2 .4850317994357677). Sai số tiền tệ ở đây tính bằng triệu VND.
- Cả106 nhóm other_groups nay đã được xem điểm qua chẩn đoán; không gọi chúng là Test mới chốt trước thu thập. Các nhóm không chồng theo ID nhưng vấn đề cùng xe đăng lại ID khác vẫn còn. Trước nghiên cứu tiếp cần build-usage lại để bao quát dataset719 và bảo vệ Test lịch sử theo checkpoint; không dùng điểm chẩn đoán này để tuyên bố model đã cải thiện.
- Không chạy unit suite, crawl, huấn luyện, đổi input hoặc push. Script báo cáo/checkpoint chưa commit; báo cáo data/experiments bị gitignore. Không còn tiến trình prepare/scoring chạy dở. Các việc dữ liệu/CV/Test tiếp theo vẫn theo mục Việc tiếp theo cụ thể.

## Báo cáo tiến độ BTL nhóm 23 — 2026-11-21

- Người dùng cung cấp yêu cầu nộp PDF tối đa3trang, tên Groupxx_ProgressReport, hạn25/11 và ảnh thông tin nhóm. Đã dùng đúng tên đề tài đăng ký: “Phân tích và dự đoán giá xe ô tô cũ”; nhóm23 gồm Hoàng Văn Bình20235664, Lê Quang Lợi20235767, Ngô Thanh Thảo20235837, Nguyễn Minh Tiệp20235845, Nguyễn Thị Khánh Vân20235869.
- Đã tạo `reports/progress/Group23_ProgressReport.pdf` (3trang A4,90155byte), nguồn chỉnh sửa `Group23_ProgressReport.tex`. Nội dung: bài toán/phạm vi giá rao bán xe cũ4–9chỗ, nguồn Bonbanh và dataset719, chia513->359/77/77 và CV/refit436, bảng CV5họmodel từ9cấu hình, Test100 so với baseline, chẩn đoán719 phân vai trò, linkGitHub, hạn chế có chứng cứ và bước tiếp theo cho báo cáo cuối kỳ. Không khẳng định đã triển khai phân cụm không giám sát hoặc hoàn thiện train/evaluate Colab.
- Đã biên dịch XeLaTeX thành công; pdfinfo xác nhận3trang A4; xuất preview và xem trực quan cả3trang, không cắt/mất chữ; pdfinfo -url xác nhận4liên kết mã nguồn đúng. Đã đọc lại textPDF, đối chiếu đủ5tên/MSSV và metric CV với artifact; script `reports/progress/verify_report.py` exit0, logkhôngOverfull/missingglyph. Kết quả/hash tại `verification.json` (SHA256 PDF bac4f472f97a8b4cec3310e4941aa4f1d52c5a719b8291c26885fc3ba4da7746).
- Tái tạo từ repo: `xelatex -interaction=nonstopmode -halt-on-error -no-shell-escape -output-directory=reports/progress reports/progress/Group23_ProgressReport.tex`; đọc lại bằng `pdftotext -layout -enc UTF-8 reports/progress/Group23_ProgressReport.pdf reports/progress/extracted.txt`; chạy `.\.venv\Scripts\python.exe reports/progress/verify_report.py`. Log/aux/preview/text tạm được ignore cục bộ trong reports/progress/.gitignore.
- Repo hiện private, báo cáo ghi rõ cần cấp quyền giảng viên trước khi chấm; không đổi visibility, mời người hoặc nộp Assignment. PDF/source/checkpoint chưa commit/push. Không huấn luyện hoặc chấm điểm mới, không chạy lại unit suite trong lượt soạn báo cáo. Công việc dữ liệu/CV còn mở giữ nguyên; không có tiến trình build đang chạy.

## Tách bản dành cho môn Khoa học dữ liệu — 2026-11-22

- Người dùng yêu cầu giữ dự án hiện tại, đưa riêng crawler và xử lý dữ liệu sang D:\DATA. Đã tạo bản sao độc lập tại `D:\DATA`; không di chuyển/sửa mã crawler/ML, model, dataset hoặc báo cáo BTL ở D:\ML\car-crawler. Chỉ cập nhật điểm neo này để ghi nhận đường dẫn.
- Bản mới có `car_crawler/` nguyên bản; package `car_data/` gồm data.py, quality.py và preprocessing.py tách từ car_price_ml, đổi namespace và thư mục xuất thành data/datasets. Có CLI prepare-data/quality/eda, phần EDA thống kê mô tả và biểu đồ, notebook `notebooks/01_Car_Data_Exploration.ipynb`, README cài/chạy PowerShell và requirements riêng. Không import car_price_ml hoặc cần model gốc.
- Sao chép raw/response (2390file), processed (4CSV), dataset đóng băng `used-cars-v1-d803ce41bc150544` (719mẫu/304loại từ1023quan sát, kèm inputs/manifest/quality). Không sao chép .venv, .git, models, experiments, báo cáo hoặc SQLite/queue cũ. Crawler tại D:\DATA sẽ tạo checkpoint riêng khi được chạy.
- Đã đối chiếu hash khi tạo và cài bản sao:2922file tổng gồm EXPORT_MANIFEST.json, khoảng82.47MB, installer exit0. Manifest nguồn/hash tại `D:\DATA\EXPORT_MANIFEST.json`. Đã đọc kiểm tra import tĩnh không còn namespace/đường dẫn phụ thuộc ML trong mã bản mới. Chưa tạo venv, cài requirements, thực thi CLI/EDA/notebook hoặc chạy kiểm thử cho bản mới; không tuyên bố đã nghiệm thu runtime.
- Vì D:\DATA nằm ngoài writable root D:\ML, thao tác cài bản sao được chạy qua exec require_escalated đã chấp thuận. Có thư mục chuẩn bị `D:\ML\data-course-staging` và helper `D:\ML\export_data_course.py`, `D:\ML\install_data_course.py` để truy vết; không có tiến trình copy đang chạy. Không crawl, fit, scoring Test hoặc push trong lượt này. Dự án ML tiếp tục theo các bước dữ liệu/CV trước; bản D:\DATA phục vụ môn học riêng.

## Đang nhập Chợ Tốt và chuẩn bị huấn luyện — 2026-11-23

- Yêu cầu mới: sao chép dữ liệu Chợ Tốt từ D:\DATA về dự án ML, phân các tập theo mục đích trước khi huấn luyện. Bổ sung mới nhất: được tra thông số xe trên mạng để bổ sung số chỗ thiếu có căn cứ.
- Đã thêm/chạy scripts/import_chotot_data.py, copy3rawCSV và response/metadata, giữ D:\DATA chỉ đọc. Import `chotot-4e1e3f4b25362e2d` tại data/imports/.../manifest.json:1237file,161087693byte, mọi hash nguồn/bản sao khớp. Snapshot90/242/243dòng, tổng575quan sát nhưng343listingriêng;305listingxeused. Chưa nhập Bonbanh mới của D:\DATA vì người dùng chỉ yêu cầu nguồn Chotot.
- Phát hiện lỗi xử lý carseats: nguyên bản không đọc thuộc tính attributes_raw.carseats nên575quan sátChotot bị đánh dấu thiếuchỗ trong bảnDATA. Đã sửa vehicle_fields để chấp nhận nhãn carseats (không giải mã code số ad.carseats). Sau sửa,51/305tinusedriêng vẫn thiếu sốchỗ (null/Khác).
- Kiểm tra offline HTML lưu trữ khớp ID/thời điểm cho305tinused,6/51tin có sốchỗ duy nhất trong tiêu đề/mô tả. Inventory chưa áp dụng: data/imports/chotot_missing_seats_inventory.json và chotot_archived_evidence_inventory.json. Có mâu thuẫn cần cách ly:listing135200353 nhãnMG4 nhưng titleMG5/máyxăng; titleFortuner135991447 nói dầu nhưng fuelxăng; một số titlecó miles trong khi mileage_v2 chưa rõ. Không tự sửa km hoặc giả sửmọixeSUV7chỗ.
- Đang tra nguồn hãng/nhà phân phối để bổ sung sốchỗ có kiểm soát, lưuURL/ngày/định danh listing và version/nguồnraw; ưu tiên trường gốc và mô tảxe, để ràsoát các cấu hình nhiều sốchỗ. Đã có nguồnHondaBrio/City5, PorscheMacan2015/2023 đều5, Viloran7, Mazda3-2018/CX5-2021 là5, FordEcoSport2018 là5, KiaMorning/Soluto5, VinFastVF6-2025 là5; chưa áp dụng sidecar hoặc tạo dataset/training mới.
- Kế tiếp: hoàn tất bổ sung thông số có provenance; prepare-data mới; build-usage cập nhật; rà ứng viêntrùng cả2nguồn và cáchlyLexus/Camrynghi vấn cùngmọinhómTest177đãbiết. Tạo versiondevelopment sạch, chốt train/validation/test70/15/15 seed42 và xuấtCSV kèmbộphậnloại/quarantine/lịch sửTest trước fit. Huấn luyện5model bằngNumPy, chọn bằngValidation, chỉmởTestmớisaukhichốtcấuhình; khôngghiđè model/Testcũ. Chưa chạy unit suite/crawl/training trong lượt này; sourcefix/importscript/checkpoint chưacommit.

### Cập nhật sau khi bổ sung số chỗ và chuẩn bị phân tập

- Đã tạo/chạy `scripts/build_chotot_supplements.py`: bổ sung 23 tin thiếu số chỗ (6 từ mô tả gốc khớp ID/thời điểm; 17 từ thông số hãng/nhà phân phối có URL và ghi rõ giới hạn suy luận theo dòng xe). Còn 28 tin chưa đủ căn cứ cấu hình, giữ thiếu. Không diễn giải code số `ad.carseats` thành số chỗ.
- Quy tắc tham chiếu tại `examples/chotot_seat_references_20261123.json`; sidecar theo đúng raw fingerprint và snapshot tại `data/enrichments/vehicle_specs_chotot_20261123.json`. `RawReader` kiểm tra hash raw và bằng chứng HTML/metadata, lưu bản đóng băng cùng dataset; không sửa CSV gốc. Cờ `seats_from_listing_description`/`seats_from_manufacturer_reference` cho phép truy vết.
- `prepare-data` đã kết thúc thành công: `used-cars-v1-516ac1b464ab4de2`, 1598 quan sát raw, 991 tin đạt phạm vi (719 Bonbanh + 272 Chợ Tốt), 607 dòng bị loại. Quality có 72 cờ kilomet thấp; các lý do loại có thể chồng nhau. Dữ liệu chuẩn này được giữ nguyên, việc cách ly thuộc phiên bản dẫn xuất riêng.
- `build-usage` đã kết thúc: `usage-2258f27cc67b6b06`, 1327 nhóm, 18 dataset, 4 experiment, 1 holdout; bảo vệ 177 nhóm Test lịch sử, không có xung đột development/Test đã ghi nhận theo ID.
- Đã thêm `--split-id` cho train: kiểm tra fingerprint split, dataset, seed và tính tách biệt nhóm trước fit. `scripts/prepare_chotot_training.py` đang chạy để tạo dataset sạch và CSV theo mục đích. Cách ly kilomet thấp/chưa rõ đơn vị, model chung chung, mâu thuẫn nguồn và ứng viên trùng; không dùng giá hoặc sai số mô hình để chọn mẫu.
- Test mới chỉ được lấy từ Chợ Tốt chưa chấm điểm. Toàn bộ 719 Bonbanh đã được xem kết quả qua chẩn đoán ngày 21/11 nên không được gọi lại là Test chưa xem. Hai ID Chợ Tốt đã xem giá khi khám phá (`128822552`, `131395400`) cũng không được chọn vào Test. Đây là holdout nguồn offline, không phải Test thời gian có quy tắc chốt trước thu thập.
- Phần còn dang dở ở thời điểm ghi: đợi script phân tập, kiểm tra số lượng/hash/phân vai, huấn luyện 5 mô hình (seed42, cấu hình cố định trước fit; linear ridge0.01, tree depth8/leaf2, forest100/depth10/leaf2), chọn theo Validation MAE rồi chấm Test mới đúng một lần. Chưa fit/chấm Test mới, chưa chạy unit suite, chưa commit/push.

### Đã phân tập và huấn luyện; chốt mô hình trước khi mở Test

- Script phân tập đã kết thúc exit0: dataset dẫn xuất `used-cars-v1-babcd287eed6c509`, split `group-35b06d21daeb4ade`. Từ 991 tin: 730 đủ điều kiện huấn luyện/đánh giá mới, 84 cách ly, 177 Test lịch sử giữ riêng. Ngoài ra có 607 dòng raw bị loại từ bước chuẩn hóa. CSV theo mục đích nằm tại `data/partitions/group-35b06d21daeb4ade/` (train/validation/test/quarantine/historical_evaluation/excluded); manifest/hash đầy đủ tại purpose_manifest.json và export_manifest.json.
- Train511 (404 Bonbanh,107 Chợ Tốt), Validation109 (91 Bonbanh,18 Chợ Tốt), Test110 (Chợ Tốt). Xác nhận không chồng observation/group giữa 3 tập; không có nhóm Test lịch sử trong dataset dẫn xuất. Có 9 cặp nghi trùng; chỉ cách ly, không hợp nhất xe tự động. Lý do cách ly có thể chồng nhau. Policy đóng băng trước fit tại `data/partitions/chotot-policy-67e5a19953e93838.json`.
- Đã lưu cấu hình trước fit tại `examples/train_chotot_20261123.json`; chạy train exit0 với --dataset-id/--usage-id/--split-id và --ridge0.01. Run mới `20261123T135027_24cfd1c2`, preprocessing chỉ fit Train, kiểm tra tải lại bundle khớp dự đoán Validation cho cả 5 model trước publish. Không ghi đè model cũ.
- MAE Validation (triệu VND): global867.376; grouped732.812; linear478.435; tree519.108; forest415.382. Đã chọn Random Forest theo Validation MAE, cấu hình100cây/depth10/leaf2/seed42. Linear đạt giới hạn10000vòng, chưa hội tụ theo tolerance1e-6; có13 dự đoán không dương trên Validation, không sửa/cắt kết quả để che lỗi.
- Tại thời điểm ghi mục này, test_evaluated=false. Bước kế tiếp: gọi evaluate --partition test đúng một lần cho run mới, ghi báo cáo và cập nhật điểm neo. Không thay cấu hình theo Test. Test mới là holdout Chợ Tốt offline, không được so trực tiếp với Test100 lịch sử để kết luận cải thiện. Chưa chạy unit suite/crawl/commit/push.

### Hoàn tất đợt Chợ Tốt — trạng thái cuối ngày 23/11/2026

**Đã làm và đã kiểm tra:**

- `evaluate --run-id 20261123T135027_24cfd1c2 --partition test` đã chạy đúng một lần, exit0. Kết quả tại `experiments/20261123T135027_24cfd1c2/evaluations/test_20261123T135053131003.json`. Model vẫn là Random Forest đã chọn trước khi chấm Test; không đổi theo kết quả Test.
- Test110 (triệu VND, lần lượt MAE/RMSE/R²): global342.023/549.577/-0.0008; grouped354.245/566.614/-0.0638; linear487.695/694.001/-0.5960; tree265.869/477.712/0.2438; **forest285.856/480.668/0.2344**. Forest MAE Validation415.382. Linear chưa hội tụ10000vòng, có23 dự đoán không dương trên Test. Không sửa hoặc bỏ các dự đoán này khỏi metric.
- Model mới: `saved_models/20261123T135027_24cfd1c2/bundle.json`, SHA256 `80923ffe69d5beb01b5fa126506103b819a20e4f82a0aed2b71e3e8c7e439bb3`. Kết quả Test mới SHA256 `7ab5568fd46bbff2a06a51815ae8386cefc09e84cfe2cb3a4359958d2c281ba0`.
- Đã thêm/chạy `scripts/inventory_chotot_evidence.py`: tái tạo đủ305 bằng chứng xe cũ từ raw/HTML, kiểm tra ID/URL/thời điểm; nội dung khớp hai inventory cũ, không ghi đè. `build_chotot_supplements` từ chối thay đổi sidecar đã đóng băng nếu nội dung khác.
- Đã thêm/chạy `scripts/report_chotot_training.py`: chỉ đọc kết quả Test đã lưu; có đúng1 file đánh giá Test. Kiểm tra hash CSV khớp bản xuất trước fit; fit lại riêng preprocessing từ Train cho cấu hình bằng đúng bundle. Model refit cũ và kết quả Test100 cũ đều có hash khớp checkpoint (không bị thay đổi).
- Báo cáo tại `reports/chotot_20261123/report.md`, dữ liệu tổng hợp/hash `summary.json`, biểu đồ `mae_comparison.png` (đã xem trực quan). Có `seats_supplemented.csv`23tin và `seats_unresolved.csv`28tin kèm tiêu đề/URL. README đã bổ sung đường dẫn, số mẫu, metric, cách nhập dữ liệu/tạo báo cáo/dự đoán và giới hạn đợt này.
- Đã chạy predict với input Fortuner hiện có của người dùng, run mới: exit0, estimated_asking_price_vnd1578227338, tuổi8, không có unseen_categories. Đây là đầu ra kỹ thuật, không xác nhận là giá thị trường chính xác. Không sửa `examples/predict_car.json` của người dùng.
- Đã build-usage lại sau run/Test mới: **`usage-894f374f455145fc`**, 1327 nhóm, 19 dataset, 5 experiment, 1 holdout; bảo vệ **287 nhóm Test** (177 lịch sử +110 mới), không có development/Test conflict theo source/listing ID. Ledger trước fit `usage-2258f27cc67b6b06` vẫn được giữ để tái tạo dataset/policy, nhưng đã stale đối với việc fit run khác vì registry đổi.
- Không có tiến trình import/prepare/train/evaluate/report đang chạy. Không crawl mới, không chạy lại unit suite/Colab, không commit/push. Mốc107 unit tests vẫn thuộc đợt004 cũ, không được tính là kiểm thử source mới. Các kiểm tra dữ liệu/artifact và các lệnh thực tế ở trên đã chạy thành công; `git -c core.whitespace=cr-at-eol diff --check` sạch ở cuối lượt (giữ CRLF nguyên bản của README, chỉ thêm30 dòng).

**Còn mở và bước tiếp theo nếu tiếp tục phát triển:**

1. Giữ110 nhóm Chợ Tốt Test mới như dữ liệu đã xem; không đưa vào fit/tuning. Dùng ledger mới nhất, không dùng ledger trước fit để né bảo vệ Test. Các tập Test cũ và model cũ giữ nguyên.
2. Rà28 tin thiếu số chỗ và84 tin cách ly theo CSV/policy; chỉ bổ sung từ cấu hình xác định/bằng chứng, tạo phiên bản mới. Xe có thể có nhiều cấu hình số chỗ (bán tải cabin, van, Carnival, S-Class) chưa được suy đoán. 9 cặp nghi trùng chưa được xác minh là cùng xe.
3. Chuẩn hóa danh mục giữa hai nguồn với provenance, bổ sung mẫu Chợ Tốt cho development. Validation đợt này chỉ có18 Chợ Tốt, Test chỉ Chợ Tốt; R²Test0.2344 và sai số còn lớn nên chưa kết luận mô hình đủ chính xác cho mọi dòng xe. Không dùng điểm Test này để chỉnh cấu hình rồi báo như Test chưa xem.
4. Tạo development mới loại287 Test cùng ứng viên liên quan, CV chỉ trên development, điều tra linear chưa hội tụ/dự đoán âm bằng Train/Validation. Chốt policy rồi thu Test thời gian mới nếu cần kết luận mới.
5. Mã nguồn thay đổi, README, checkpoint, các script/reference mới và báo cáo chưa commit. Notebook chia sẻ hiện vẫn là snapshot/model cũ; chưa cập nhật model hoặc dữ liệu đợt này lên Colab/GitHub. Khi người dùng yêu cầu xuất bản mới cần cập nhật notebook tương ứng.

**Lệnh mở lại kết quả (không chấm lại Test):**

```powershell
cd D:\ML\car-crawler
& '.\.venv\Scripts\python.exe' -m scripts.report_chotot_training
& '.\.venv\Scripts\python.exe' -m car_price_ml predict --run-id 20261123T135027_24cfd1c2 --input examples/predict_car.json
```

## Đối chiếu số lượng Chợ Tốt tại D:\DATA — 2026-11-23

- Người dùng cho biết đã crawl hơn 10000 tin tại DATA. Đã kiểm tra lại trực tiếp thư mục D:\DATA, CSV raw/processed, manifest dataset và SQLite thay vì mặc định các con số cũ còn đúng. Trong bản filesystem hiện đọc được vẫn có 3 snapshot Chợ Tốt: 90/242/243 dòng, tổng 575 quan sát, 343 listing ID riêng biệt; hash cả 3 raw CSV khớp bản đã nhập sang ML. Không tìm thấy tệp tabular khác chứa hơn 10000 tin trong cây D:\DATA đã duyệt (bỏ môi trường/cache).
- SQLite `D:\DATA\data\checkpoints\crawler.sqlite3` được mở bằng URI mode=ro&immutable=1 sau khi xác nhận không có WAL. Đếm bảng items: Chợ Tốt 575 quan sát/343 listing; rejected không có dòng. Hash database trước/sau khớp, không tạo hoặc sửa database nguồn. Audit: `reports/chotot_20261123/source_count_audit.json`.
- Cấu hình lượt `20261123_195539_270279_f04ffb` có max_pages=10000/max_urls=10000 nhưng đó là giới hạn đặt ra. Kết quả thực tế trong DB/log: status complete, 259 URL done, 243 items; lượt trước complete với 258 URL/242 items. Lượt đầu paused với 100 URL done/104 pending/90 items. Chưa có bằng chứng hơn 10000 tin đã được lưu trong nguồn hiện truy cập.
- Đã tìm được nguyên nhân cụ thể khiến lượt complete sớm: max_depth=3; trang danh sách 13/14/15 được xếp ở depth3. HTML trang15 còn liên kết trang16/17/18, nhưng các liên kết này không vào queue. Scheduler.add bỏ liên kết khi depth>max_depth; engine dùng complete khi queue hết. Vì vậy complete không đồng nghĩa đã duyệt hết tin trên website hoặc đạt max_pages.
- Đã hỏi người dùng đường dẫn/ảnh của tệp hoặc log hiển thị hơn 10000; chưa có phản hồi tại thời điểm ghi. Có thể còn bộ dữ liệu khác ngoài bản D:\DATA đang truy cập, cần đối chiếu đường dẫn cụ thể trước khi kết luận về bộ đó. Chưa thay đổi crawler D:\DATA, chưa crawl thêm/fit/chấm Test hoặc thay dataset/model. Không đưa 10000 từ setting vào số lượng mẫu thực tế.

## Đổi liên kết mã nguồn trong báo cáo tiến độ sang Colab — 2026-11-24

- Người dùng xác nhận notebook đã đưa lên Colab lấy từ `D:\ML\colab-demo\Car_Crawler_Visual.ipynb` (193 ô, có model mẫu refit, chưa nhúng dataset). File này khác bản trong car-crawler/notebooks; các cập nhật notebook tiếp theo cần dùng đúng bản colab-demo, chưa chỉnh sửa notebook trong lượt đổi báo cáo này.
- Theo yêu cầu mới, đã sửa `reports/progress/Group23_ProgressReport.tex`: thay URL GitHub bằng `https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing`; bỏ các liên kết GitHub phụ và ghi chú repo private/commit; mô tả vị trí mã nguồn trong các phần B/C/D–E và demo H của notebook. Phần bàn giao chuyển sang chia sẻ notebook và dữ liệu cho giảng viên. Giữ ngày chốt số liệu 21/11/2026 và các bảng số liệu của báo cáo, không cập nhật sang thí nghiệm Chợ Tốt trong yêu cầu đổi link này.
- Đã biên dịch XeLaTeX thành công, xuất lại `reports/progress/Group23_ProgressReport.pdf` (3 trang A4). pdfinfo -url xác nhận một annotation URL đúng Colab, không có URL GitHub. Đã trích xuất text, đối chiếu tên/MSSV, số liệu CV và giới hạn trang; log không có Overfull/missing glyph. Đã xem ảnh trang3, liên kết và các mục cuối không bị cắt.
- Bộ đối chiếu tài liệu `reports/progress/verify_report.py` được cập nhật kiểm tra URL Colab và loại URL GitHub; chạy exit0. Kết quả/hash tại verification.json: SHA256 PDF mới `8f2eb1535a906da7d81932fbbe6cf67f9d9aa939d4930399cb25bf1272bf8181`.
- Bản trước khi đổi link (PDF/TEX/verification) lưu tại `reports/progress/.history/before_colab_bac4f472f97a/`, đã xác nhận SHA256 PDF cũ khớp điểm neo. Thư mục .history được ignore. Lỗi encoding khi in tiêu đề notebook ở bước sao lưu đã được xử lý bằng stdout UTF-8 và đọc lại thành công; sao lưu hoàn tất trước khi sửa file.
- Chưa xác minh được nội dung/quyền truy cập notebook online bằng công cụ; URL sử dụng đúng liên kết người dùng cung cấp. Không thay đổi chia sẻ Google, không đăng tải hoặc nộp báo cáo, không chạy ML/unit suite/crawl/commit/push. Việc tiếp theo nếu người dùng yêu cầu: cập nhật dữ liệu/mã notebook tại đúng đường dẫn colab-demo hoặc cập nhật số liệu báo cáo thành một mốc mới riêng.

## Bỏ hai đoạn chú thích trong báo cáo — 2026-11-24

- Theo ảnh và yêu cầu người dùng, đã xóa dòng “Ngày chốt số liệu / Hạn nộp báo cáo tiến độ” bên dưới tiêu đề và toàn bộ chú thích chữ nhỏ bắt đầu “Dataset:” bên dưới bảng nguồn/quy mô. Đối chiếu nguồn TEX với bản sao xác nhận chỉ hai đoạn note này bị xóa.
- Đã biên dịch lại PDF thành công, vẫn 3 trang A4; trích xuất text xác nhận mã dataset và hạn nộp đã được bỏ. Bộ đối chiếu tài liệu verify_report.py exit0, tên/MSSV và bảng metric còn đầy đủ, không Overfull/missing glyph. Đã xem ảnh trang1, cả hai đoạn đã biến mất và bố cục không bị cắt; link Colab tại trang3 vẫn đúng.
- Bản nộp mới: `reports/progress/Group23_ProgressReport.pdf`, SHA256 `1ed51b101e9a5f0f5137550254c3485fdcef2ce09867c91d85190f0c4f2ef004`. verification.json cập nhật. Bản trước chỉnh sửa được lưu tại `.history/before_remove_notes_8f2eb1535a90/` trong thư mục báo cáo. Không thay đổi dữ liệu/model/notebook, không commit/push hoặc nộp báo cáo bên ngoài.

## Chuẩn bị gói dữ liệu gửi giảng viên — 2026-11-24

- Người dùng hỏi cách đưa các tập dữ liệu cho giảng viên theo yêu cầu báo cáo tiến độ. Đã đối chiếu bản PDF hiện tại: các bảng vẫn là Bonbanh719, thí nghiệm ban đầu513, CV/refit436 và Test100. Vì vậy gói dữ liệu kèm báo cáo được đóng băng theo đúng các phiên bản này, không thay bằng split Bonbanh+Chợ Tốt511/109/110 của đợt phát triển sau.
- Đã thêm/chạy `scripts/export_progress_datasets.py` (exit0). Xuất `reports/progress/Group23_Datasets_ProgressReport.zip`, 800541byte, 23tệp; thư mục giải nén có sẵn tại `reports/progress/Group23_Datasets_ProgressReport/`. SHA256 ZIP `43d2834072208dba39cd48fa9222c96797cfc1d7c7e5afbe94b6d207f4b5e924`.
- Nội dung: 4rawCSV tổng1023 quan sát; clean719/excluded304; Train359/Validation77/Test77 theo split lịch sử; development436 theo đúng training_ids refit; Test độc lập100 giữ nguyên file đóng băng; other_groups106 dùng chẩn đoán; metadata split/folds/IDs/policy/manifest, DATA_SCHEMA.txt và README.txt tiếng Việt. CSV UTF-8 BOM, hướng dẫn đơn vị VND/km/lít và cách hiểu các phiên bản quan sát.
- Đã xác minh nguồn manifest/archive và hash split/refit/holdout/folds trước export; đúng số dòng theo báo cáo; các tập ban đầu không chồng nhóm, development đúng Train+Validation và không chồng Test77/Test100. Đọc lại ZIP từ ổ đĩa, mọi hash trong manifest và số dòng CSV đều khớp. Không chạy lại model, chấm Test hay unit suite.
- README giải thích development436 là hợp Train359+Validation77; snapshot719 có thể chứa quan sát mới hơn của cùng nhóm, không tự thay thế dòng của thí nghiệm đóng băng. Test lịch sử và other106 đều đã xem. Gói phục vụ đọc/đối chiếu dữ liệu, không mang toàn bộ HTML/JSON response/model/experiments cho CLI verify đầy đủ; Colab hiện chưa tự nạp gói này.
- Hướng dẫn bàn giao: tải ZIP lên Google Drive, cấp quyền Người xem và gửi link cùng PDF/Colab; nếu Assignment cho phép thì đính kèm ZIP trực tiếp. Chưa upload, gửi thông báo, đổi quyền Google hoặc nộp Assignment. PDF và notebook chưa chỉnh trong lượt đóng gói này. Khi có link dữ liệu thực, có thể thêm link vào báo cáo/Colab theo yêu cầu tiếp theo.

## Đọc và giải thích kiến trúc, thuật toán, công thức — 2026-11-25

- Theo yêu cầu phân tích dự án, đã đọc lại engine/downloader/retry/rate limiter, normalizer/validator, data/splitting, preprocessing, baseline/linear/tree/forest, training/CV/refit, evaluation và prediction. Đây là lượt giải thích từ mã nguồn và artifact đã lưu, không huấn luyện/chấm Test hoặc chạy unit suite.
- Đã đọc payload của đúng notebook `D:\ML\colab-demo\Car_Crawler_Visual.ipynb`: 193 ô; embedded run `refit_20261112T014726_ec981a7e`, selected decision_tree, preprocessing fit436 mẫu/116 cột, không nhúng dataset. Các chương A–H khớp hướng dẫn nguồn/demo. Khi đọc payload phải bỏ qua các ô %%writefile; một lần introspection nhầm chuỗi PAYLOAD_B64 trong source exporter đã được sửa điều kiện đọc, không thực thi notebook hoặc sửa mã dự án.
- Đã đối chiếu bundle local mới `20261123T135027_24cfd1c2`: selected random_forest, preprocessing fit511 mẫu/130 cột; tree depth8/leaf2, forest100/depth10/leaf2/sqrt, linear alpha0.03/ridge0.01/tolerance1e-6/max10000 và converged=false. Bundle cũ chỉ lưu Tree đã chọn cùng hai baseline; bundle mới lưu đủ5 mô hình. Không gộp số liệu của hai đợt để diễn giải báo cáo/Colab.
- Công thức đối chiếu: tuổi xe theo năm quan sát/định giá UTC+7, kilomet/năm chỉ khi tuổi>0; numeric median imputation từ Train rồi chuẩn hóa mean/std(ddof0), cờ thiếu0/1; categorical MISSING/OTHER/UNKNOWN và known>=5 mẫu; baseline nhóm tối thiểu20 ở cả mức brand/model và brand. Linear loss mean squared error + lambda||w||², gradient có hệ số2, bias không regularize, dừng theo norm gradient. CART tối thiểu SSE hai nhánh, lá là mean; Forest bootstrap kích thướcTrain và lấy trung bình các cây. MAE chọn model (Validation hoặc pooled OOF theo nhánh pipeline); Test dùng metric giá VND gốc, không cắt dự đoán âm trong bảng đánh giá.
- Đã đọc kết quả Test đã lưu để giải thích; không gọi evaluate hoặc predict mới. Bản báo cáo vẫn là Bonbanh719/Train359-Val77-Test77/CV-refit436/Test100; đợt Chợ Tốt là dataset730/Train511-Val109-Test110. Các công việc dữ liệu/Colab chưa hoàn tất trước đó vẫn giữ nguyên.

## Kiểm tra repository và collaborators — 2026-11-29

- Đã kiểm tra Git local và gọi GitHub REST API bằng các yêu cầu GET qua thông tin đăng nhập Git đã lưu; không ghi token vào file hoặc log. Sandbox ban đầu không truy cập được credential/network; lần đọc ngoài sandbox đã thành công.
- Repo hiện tại: `https://github.com/Kalash1022/used-car-price-prediction`, ID `1445252250`, private, owner `Kalash1022`, nhánh mặc định `main`. HEAD local và main trên GitHub đều là `732ecb4f62c09204378ede097c16f4f0f4469b9b`; commit ngày 16/11/2026, GitHub chưa có các thay đổi phát triển sau đó.
- Git status có 7 file tracked đã sửa và 11 mục untracked (bao gồm thư mục reports, không phải tổng số file bên trong). Chỉ cập nhật điểm neo trong lượt kiểm tra; không commit, push, pull hoặc đổi quyền.
- Danh sách có quyền truy cập đã được API xác nhận: `Kalash1022` (owner/admin), `hvb1412`, `KVan11`, `NgoThao0111` (đều write). Một lời mời đang chờ: `Mint04102005`, quyền write, tạo ngày 25/11/2026; chưa tính là collaborator đã chấp nhận.
- Đã kiểm tra repo metadata, HEAD nhánh, toàn bộ danh sách collaborators và invitations (không có trang tiếp theo). Không chạy test/huấn luyện/đánh giá. Bước tiếp theo chờ yêu cầu của người dùng; việc đồng bộ các thay đổi local lên GitHub và cập nhật Colab vẫn còn dang dở.

### Kiểm tra email công khai — 2026-11-29

- Theo yêu cầu người dùng, đã đọc lại danh sách collaborators/invitations và trường email công khai của các hồ sơ qua GET GitHub API. Hai collaborator đã chấp nhận có email công khai; owner và một collaborator chưa công khai email. Tài khoản đang chờ nhận lời mời cũng có email công khai.
- Đã trả kết quả kèm liên kết hồ sơ cho người dùng; không lưu địa chỉ email vào repo. Giá trị email thiếu chỉ có nghĩa hồ sơ không công khai email qua API, không chứng minh tài khoản chưa có email. Không thay đổi quyền, gửi lời mời hay liên hệ các tài khoản.

## Đánh giá mô hình hiện tại — 2026-12-06

- Đã kiểm tra danh sách model/experiment, báo cáo và kết quả đã lưu: model local mới nhất `20261123T135027_24cfd1c2`, chọn Random Forest theo Validation. Hash bundle và kết quả Test khớp checkpoint ngày 23/11; chỉ có một tệp đánh giá Test cho run này.
- Test110 Chợ Tốt: MAE 285,856 triệu VND, RMSE 480,668 triệu, R² 0,2344; global median MAE 342,023 triệu. Kết quả theo hãng trích từ cùng JSON, các nhóm nhỏ nên chỉ có tính tham khảo. Decision Tree Test MAE 265,869 triệu nhưng chọn Forest trước khi mở Test; linear chưa hội tụ và có 23 dự đoán không dương trên Test.
- Đã đối chiếu phân tập 511/109/110 và giới hạn Test toàn Chợ Tốt, Validation chỉ 18 Chợ Tốt; Test này đã được xem và không phải Test thời gian. Notebook Colab theo bản local đã kiểm tra trước đó vẫn dùng model cũ; chưa xác minh trạng thái online mới. Các thay đổi local vẫn chưa commit.
- Đợt này chỉ đọc artifact và tính hash, không huấn luyện hoặc chấm lại Test. Bước tiếp theo nếu phát triển: bổ sung development, điều tra chất lượng và linear bằng Train/Validation, khóa cấu hình rồi đánh giá trên Test thời gian mới; tiếp tục bảo vệ các nhóm Test đã xem.

## Nhập dataset DATA và phân tập — 2026-12-11 (đang làm)

- Người dùng cung cấp `D:\DATA\data\datasets\used-cars-v1-cefc90b244c173b6\observations.csv` để chia tập phục vụ huấn luyện. File có 48.664 dòng, SHA256 `8485e7f57efce5b7163676631ad3347f2fc27cc8f69c1f578a38d1b170a65044`, khớp manifest nguồn; 64.501 đầu vào/15.837 bị loại. Source theo manifest là dataset chuẩn mới; không chỉnh dữ liệu tại D:\DATA.
- Đang thiết kế bản dẫn xuất trong D:\ML phù hợp schema/kiểm tra của pipeline ML tại đây, bảo vệ các nhóm Test cũ và rà khả năng rò rỉ theo tin trùng. Cần phân tập và kiểm tra thực tế trước khi huấn luyện; chưa tạo split/model mới.
- Chất lượng nguồn vẫn có cờ rà soát: 1.900 mâu thuẫn kilomet, 4.550 kilomet 0 chưa xác minh; 2.827 kilomet ước lượng cho phân tích trên toàn dataset. Không sử dụng giá trị ước lượng này làm đầu vào khi nó được tính trước chia tập; cần giữ các trường gốc và xử lý thiếu bằng Train. Dataset nguồn có 22.251 đầu vào lưu trữ, tránh giả định manifest của pipeline DATA tự tương thích với pipeline ML cũ.

### Đã phân tập, đang kiểm tra huấn luyện

- Script `scripts/prepare_data_20261211.py` đã tạo dataset dẫn xuất `used-cars-v1-dec485021d010071`, split `group-a8b86ddc17b8a764`; 47.965 tin được chia Train 33.762 / Validation 7.233 / Test 6.970, seed42. Các CSV và manifest/hash tại `data/partitions/group-a8b86ddc17b8a764/`; bản gốc CSV và manifest được lưu trong `data/ml/used-cars-v1-dec485021d010071/inputs/parent/`.
- Tách riêng 281 nhóm Test lịch sử trùng ID và 418 tin có ảnh/chữ ký thuộc tính trùng ứng viên Test lịch sử; đây là ứng viên, chưa xác nhận cùng xe. Các nhóm đã biết và ứng viên ảnh/thuộc tính được đưa về development thay vì Test. Gom tin theo ảnh hoặc chữ ký thuộc tính vào cùng tập: 34.069 cụm, 7.022 cụm có nhiều tin. Những quy tắc này không đảm bảo phát hiện mọi tin trùng.
- Đặt missing cho kilomet của 6.411 tin có trạng thái conflict/zero_unverified trong dataset ML dẫn xuất, giữ bằng chứng giá trị ban đầu trong ảnh chụp nguồn; không sử dụng trường kilomet ước lượng từ toàn dataset. Giữ các cờ chất lượng khác để rà soát. Chưa khẳng định mọi giá/trường đã chính xác.
- `used-cars-v1-7fa7fb799a1e8a8d` và `group-f5b7a48bf7f826a4` là lần chuẩn bị đầu bị thay bằng bản trên vì cần giữ cả các nhóm đã xem trước đây ra khỏi Test mới; giữ lại để truy vết, không dùng huấn luyện.
- Script đã đối chiếu hash nguồn, số dòng, nhóm không giao, giữ cụm cùng tập và đọc lại CSV; chưa huấn luyện hoặc đánh giá Test. Kiểm tra tiếp usage ledger/khả năng tài nguyên trước khi fit; không chỉnh nguồn D:\DATA.

### Đã huấn luyện trên phân tập DATA — 2026-12-11

- Đã chạy preflight `check-usage` với `usage-894f374f455145fc`: allowed, 0 nhóm Test lịch sử bị chặn trong dataset dẫn xuất. Kiểm tra độc lập xác nhận 0 ID lịch sử trong Test, 6.411 giá trị kilomet có trạng thái không đáng tin được để thiếu, không có trường kilomet ước lượng trước chia trong CSV ML. Chạy lại script phân tập cho cùng dataset/split/hash; script đọc các dataset local để rà lịch sử nên kết quả tái tạo phụ thuộc các dataset local hiện có. Snapshot script gắn với dataset dẫn xuất; tập và manifest đã được lưu cố định.
- Huấn luyện run `20261211T092604_3c86b8ba`: 33.762 Train/7.233 Validation/6.970 Test, preprocessing fit 33.762 Train, 378 cột. Cấu hình chạy thử: seed42, min_category_count50, linear500 vòng/ridge0,01, tree depth8/leaf2, forest20 cây/depth10/leaf2, không vẽ biểu đồ. Đã tải lại model, đối chiếu dự đoán Validation cho cả 5 thuật toán trong quy trình train, hash bundle khớp manifest.
- MAE Validation triệu VND: median toàn bộ515,520; median nhóm285,105; linear384,590; tree266,394; forest345,923. Decision Tree được chọn theo Validation, RMSE Validation777,004 triệu và R²0,658. Linear chưa hội tụ sau500 vòng và có640 dự đoán không dương trong Validation. Chưa chấm Test6.970 và chưa dùng Test chọn mô hình.
- Đã chạy predict bằng `examples/predict_car.json` thành công với model mới; đây là kiểm tra kỹ thuật, không xác thực giá thị trường. Hướng dẫn và phân vai CSV trong `data/partitions/group-a8b86ddc17b8a764/README.md`; report gốc của run ở `experiments/20261211T092604_3c86b8ba/report.md`.
- Lệnh huấn luyện đã dùng: `python -m car_price_ml train --dataset-id used-cars-v1-dec485021d010071 --split-id group-a8b86ddc17b8a764 --usage-id usage-894f374f455145fc --min-category-count 50 --max-iterations 500 --ridge 0.01 --forest-estimators 20 --no-plots` (OpenBLAS/OMP 2 threads). Ledger này được dùng trước run và nay đã cũ; đang chạy `build-usage` để bảo vệ Test mới. Không lặp lại lệnh fit với ledger cũ. Bước tiếp theo: chờ ledger mới và ghi kết quả, sau đó chỉ đánh giá Test khi cần; giữ Test ngoài tuning.

### Trạng thái cuối lượt

- `build-usage` không hoàn thành trong thời gian theo dõi và đã được dừng; chưa tạo ledger mới. Kiểm tra theo tiến trình cho thấy việc xác minh nhiều file lưu trữ cũ chậm, chưa xác định chính xác nguyên nhân. Các ID Test mới vẫn được cố định trong split/CSV và manifest run, nhưng chưa có ledger mới đăng ký chúng. Ledger cũ đã stale sau run; không dùng lại để huấn luyện hoặc chia dữ liệu mới. Cần chạy hoàn tất `python -m car_price_ml build-usage` trước đợt phát triển sau và kiểm tra 6.970 nhóm Test mới được bảo vệ.
- Không có tiến trình build-usage hay kiểm tra dataset còn chạy. Chưa chạy unit suite hoặc chấm Test; không commit/push, không thay đổi D:\DATA. Các tập và model ở trên đã được xuất thành công.

## Đồng bộ mã nguồn lên GitHub — 2026-12-11

- Theo yêu cầu người dùng, đã fetch `origin/main` và đối chiếu trước commit: nhánh local và remote đều ở `732ecb4`, không có commit mới của nhóm cần tích hợp. Chuẩn bị commit các thay đổi mã nguồn, README, tài liệu, ví dụ và script; dữ liệu/model/experiments được gitignore, báo cáo và ZIP chỉ nằm local.
- Đã cập nhật README với dataset/run ngày 11/12, ghi rõ Test chưa chấm, model và các CSV chưa đi kèm repo, ledger cũ không còn dùng được và notebook chưa cập nhật. Các script theo snapshot có đường dẫn/nguồn local cụ thể; không mặc định clone là tái tạo được lịch sử.
- Đã kiểm tra JSON ví dụ, `git diff --check`, trợ giúp CLI và chạy `python -m unittest discover -s tests`: **107 test thành công**. Không huấn luyện hoặc chấm Test trong lượt push. Cần hoàn thành `build-usage` trước lượt phát triển tiếp theo để bảo vệ 6.970 nhóm Test mới.
- Sau commit, push `main` lên `origin` và đối chiếu mã commit từ remote; kết quả đẩy thực tế sẽ được thông báo trong hội thoại.

## Đánh giá Test model DATA — 2026-12-11

- Theo yêu cầu người dùng đã gọi `python -m car_price_ml evaluate --run-id 20261211T092604_3c86b8ba --partition test` một lần. Trước khi chạy đã xác nhận model/split đúng, hash model khớp manifest, `test_evaluated=false` và chưa có kết quả Test. Đã chốt Decision Tree bằng Validation từ trước; không đổi model theo Test.
- Test 6.970 mẫu (MAE/RMSE triệu VND, R²): global median 490,978/1104,627/-0,0753; grouped median 280,132/757,917/0,4938; linear 376,081/748,499/0,5063; Decision Tree 263,316/554,357/0,7292; Random Forest 331,370/713,416/0,5515. Linear có 584 dự đoán không dương, chưa hội tụ ở lần fit; các giá trị được giữ trong metric.
- Kết quả tại `experiments/20261211T092604_3c86b8ba/evaluations/test_20261211T094812401453.json`, SHA256 `4cd90f54fdafb357852d7626779880caa002bae35be11d8e8baa67601fa9d362`; manifest run đã ghi `test_evaluated=true`. Đã đọc lại file và xác nhận có đúng một tệp Test; README cùng README phân tập đã cập nhật trạng thái.
- MAE Test Decision Tree theo hãng (số mẫu): Toyota 224,97 triệu (1408), Hyundai 197,99 (726), Mercedes Benz 400,50 (721), Kia 212,65 (697), Ford 202,72 (650), Mazda 111,24 (401). Chênh lệch theo hãng không kiểm soát khác biệt về giá, dòng xe hay dữ liệu.
- Test là chia ngẫu nhiên theo cụm trên snapshot đã thu thập, không phải dữ liệu tương lai; các tin trùng chưa chắc được phát hiện hết. 699 tin lịch sử/nghi trùng được tách riêng; 6.411 kilomet không rõ được để thiếu. Không dùng Test đã xem để tuning hoặc trình bày như Test mới; trước phát triển tiếp, hoàn thành build-usage mới và kiểm tra 6.970 nhóm Test được bảo vệ. README/checkpoint thay đổi local chưa push; artifacts model/evaluation/data vẫn gitignored.

### Đề xuất cải thiện — 2026-12-11

- Đã đối chiếu kết quả Test đã lưu và code preprocessing/tree/forest/linear để giải thích hướng cải thiện. Ưu tiên hoàn tất ledger bảo vệ Test, rà trùng/chất lượng và chuẩn hóa hãng/dòng/địa điểm, thử đặc trưng sẵn có ở thời điểm dự đoán và điều chỉnh cấu hình bằng development/CV. Sau khi chốt cần Test thời gian mới; không dùng Test đã xem để tuning.
- Các giá trị độ sâu, số cây, tần suất category và phương án log giá là đề xuất thí nghiệm, chưa chứng minh cải thiện. Bảo toàn yêu cầu tự cài ML cốt lõi Python/NumPy. Không train, đánh giá lại hoặc sửa code trong lượt tư vấn.

## Rà soát đầu vào Train và Validation — 2026-12-11

- Theo yêu cầu người dùng, đã thêm/chạy `scripts/audit_development_data_20261211.py` trên split `group-a8b86ddc17b8a764`: 33.762 Train + 7.233 Validation, tổng 40.995 tin, không mở CSV Test. Kiểm tra hash hai CSV theo export manifest, không trùng group ID giữa hai tập; hai file audit giá/mô tả nguồn khớp manifest D:\DATA.
- Kết quả: thiếu trim 18.765; dung tích thiếu với xe cần áp dụng 20.781, riêng 1.653 xe điện không áp dụng; thiếu seller_type 19.891; kilomet thiếu trong input 5.469, gồm 1.614 mâu thuẫn, 3.852 số 0 chưa xác minh và 3 thiếu gốc. Có 583 cờ giá mâu thuẫn mô tả, 428 cờ giá thấp cần rà, 427 cờ số chỗ mâu thuẫn. Cờ và trường thiếu có thể chồng nhau; trích xuất chưa xác nhận đúng hay sai.
- Dò thêm kilomet nguyên gốc sau khi đã để missing ở ML: phát hiện 268 cặp ứng viên Train/Validation trùng chữ ký thuộc tính và kilomet gốc, mọi cặp có ít nhất một tin mileage_status=conflict; không có ứng viên do URL ảnh trùng, một số tiêu đề khác phiên bản. Đây chưa chứng minh cùng xe hoặc rò rỉ; cần đối chiếu mô tả/ảnh, quyết định bằng chứng trước khi nhóm hoặc cách ly. Không tự sửa hay loại mẫu.
- Báo cáo `reports/data_audit_20261211/README.md`, `summary.json`; CSV UTF-8 BOM gồm priority_review 8.492 tin, missing_fields_review 32.209 tin, cross_split_duplicate_candidates 268 cặp, normalization_candidates 105 nhóm, source_evidence 5.082 dòng. Ví dụ SantaFe/Santa Fe, CX5/CX 5/CX-5, Đăk Lăk/Đắk Lắk; đề xuất chưa áp dụng, tên model/trim cần xét theo hãng. 6.045 tin ghi origin='đang cập nhật' là chưa rõ, không phải nước xuất xứ. Seller_type chỉ dealer hoặc thiếu, không suy ra cá nhân.
- Script đã chạy hai lần với cùng SHA256 summary `99ee45139e9d9b82e866e9a64c243416710f15c983e4db376ca52240d7ee60be`; đối chiếu hash CSV đầu vào và số dòng/hash đầu ra, xác nhận 268 cặp đều Train/Validation và có ít nhất một conflict; kiểm tra cú pháp Python thành công. Lệnh kiểm tra in JSON ban đầu lỗi do key tuple, đã sửa và chạy thành công; không ảnh hưởng script/dữ liệu. Không đọc toàn bộ HTML, không train/predict/chấm lại Test hoặc sửa dataset/model nguồn, không chạy unit suite/commit/push.
- Bước tiếp theo: rà ưu tiên cờ giá, chỗ, kilomet và 268 cặp theo bằng chứng lưu trữ; chỉ khi xác định đủ chứng cứ tạo quy tắc/sidecar và dataset mới. Trước fit tiếp cần hoàn thành ledger mới bảo vệ Test đã xem, không dùng Test làm tập chọn quy tắc hay tuning.

## Xử lý dữ liệu đầu vào — 2026-12-11 (đang làm)

- Người dùng yêu cầu xử lý dữ liệu đã cung cấp. Đang tạo phiên bản dẫn xuất Train/Validation, giữ nguồn D:\DATA, dataset cũ và Test đã xem; chuẩn hóa có giới hạn, lưu log thay đổi, cách ly ứng viên trùng/mâu thuẫn thay vì tự khẳng định hay xóa. Không huấn luyện trước khi có ledger mới bảo vệ Test.
- Đã đối chiếu các biến thể hãng/dòng cụ thể trong development: SantaFe/Santa Fe thuộc Hyundai, CX5/CX 5/CX-5 thuộc Mazda, CRV/CR V/CR-V thuộc Honda, C class/C Class thuộc Mercedes Benz; cần áp dụng theo cặp hãng/dòng, không chuẩn hóa mơ hồ toàn bộ model/trim. Chưa xuất dataset mới ở thời điểm ghi này.

### Hoàn thành dataset development dẫn xuất

- Đã tạo `car_price_ml/cleaning_rules_20261211.py` với quy tắc Unicode NFC/loại khoảng trắng thừa, các alias tường minh theo hãng+dòng, MINI→Mini, Đăk Lăk→Đắk Lắk, Tp.HCM→TP Hồ Chí Minh; origin `đang cập nhật` chuyển missing. Không gom quốc gia xuất xứ vào nhập khẩu/lắp ráp khi thiếu căn cứ; không thay đổi pipeline dự đoán của model cũ. Dùng cùng quy tắc này cho tiền xử lý model mới và đầu vào dự đoán model mới.
- Đã thêm/chạy `scripts/clean_development_20261211.py`, tạo dataset `used-cars-v1-e2136ec181400003` tại `data/ml/used-cars-v1-e2136ec181400003/`: từ 33.762 Train + 7.233 Validation giữ 32.564 Train + 6.867 Validation = 39.431; cách ly 1.198 + 366 = 1.564. Các tập giữ phân vai cũ, không đưa 6.970 Test vào dataset. Đây là development đã dùng, không có Test độc lập mới.
- Cách ly 370 observation thuộc 268 cặp nghi trùng Train/Validation, chưa kết luận trùng; thêm các cờ mâu thuẫn giá 583, số chỗ 427, năm 178, giá mơ hồ 31, giá xe hỏng 1, giá quá thấp 1. Lý do có thể chồng nhau. Tất cả tin cách ly còn nguyên tại `quarantine.csv`/`excluded.csv`, không xóa. Giữ riêng các tin cần kiểm tra, không tự chọn giá/km/chỗ từ mô tả. Các giá trị giá, kilomet, năm, số chỗ và group_id trên 39.431 mẫu được giữ khớp nguồn.
- Có 8.203 observation được chuẩn hóa, 8.648 sự kiện thay đổi: brand37, location1158, model1676, origin5777. `changes.csv` ghi before/after/rule từng trường; `inputs/` lưu hai CSV nguồn, candidate list, policy/rules và script; `manifest.json`/`cleaning_summary.json` có hash, `quality.md` thống kê. Sau xử lý vẫn thiếu trim17.895, kilomet5.176, seller19.037, dung tích cần áp dụng19.725; xe điện không áp dụng dung tích1.604, còn 412 cờ giá thấp cần rà. Không tự điền theo thống kê toàn tập.
- Đã đối chiếu 40.995 input = 39.431 accepted + 1.564 quarantine, không chồng ID, giữ nguyên partition, không chồng observation ID với Test trong split; phát lại toàn bộ 8.648 sự kiện từ before/after khớp CSV đầu ra. Hash kết quả Test cũ không đổi. Chạy lại script cho cùng ID và SHA summary `6af29bd369ccfbd86bdf47ff00578b92dab7272cf0638eab3bb84ee13e262bce`. Kiểm tra quy tắc theo brand, không mutate input, idempotent, giữ số km25/giá và xử lý xe điện thành công. Kiểm tra đầu dùng chữ Unicode qua PowerShell bị sai encoding nên assertion thất bại; đã chạy lại bằng Unicode escape, thành công; dữ liệu thực được đọc/ghi UTF-8 đúng.
- Chưa huấn luyện/chấm Test trên dataset mới; model cũ không đổi. Ledger mới vẫn chưa hoàn thành và Test đã xem cần được bảo vệ trước fit tiếp; việc huấn luyện về sau cần pipeline dùng quy tắc trên nhất quán với predict và Test độc lập mới. README và các file code/audit mới chưa commit/push; nguồn D:\DATA không chỉnh sửa.

### Kiểm tra các vấn đề còn lại — 2026-12-11

- Theo câu hỏi người dùng, đã đọc lại `cleaning_summary.json`, `observations.csv`, cờ và thống kê theo nguồn của dataset `used-cars-v1-e2136ec181400003`, không chỉnh dataset hay chấm model. Trong 39.431 tin được giữ: thiếu trim17.895, seller19.037, kilomet5.176, origin5.890, body_type3.597; dung tích thiếu ở xe cần áp dụng19.725 và không áp dụng với 1.604 xe điện.
- Còn 412 cờ giá thấp, 272 cờ mâu thuẫn nhiên liệu và 176 cờ mâu thuẫn hộp số trong tập giữ; là dấu hiệu rà soát, không mặc định dữ liệu sai. `seller_type` chỉ dealer/thiếu, riêng toàn bộ 4.995 tin Oto còn thiếu. Các trường thiếu và cờ có thể chồng nhau. 1.564 tin đã cách ly vẫn cần kiểm tra thủ công.
- Chưa huấn luyện model trên dataset này; quy tắc làm sạch mới chưa được nối vào predict/model mới. Test mới độc lập chưa có và usage ledger vẫn chưa cập nhật. Kết quả Test run 20261211 cũ không đại diện trực tiếp cho phiên bản dữ liệu sau xử lý.

## Tra cứu thông số theo hãng, phiên bản và năm — 2026-12-11 (đang làm)

- Người dùng cho phép tìm thông số xe trên mạng để bổ sung dữ liệu theo năm sản xuất. Đã kiểm tra 19.725 tin thiếu dung tích áp dụng trong development; nhiều tin thiếu phiên bản nên không đủ căn cứ chỉ từ năm. Đang rà tài liệu Toyota/Kia theo dòng xe, phiên bản, nhiên liệu, năm và xuất xứ, lưu nguồn và mức suy luận; không điền kilomet, giá, loại người bán hay tự đoán cho xe chưa rõ cấu hình.
- Đã tìm catalogue Toyota Vios 2023/2024 (1.496 cc), tài liệu đại lý Toyota Corolla Cross (1.798 cc), Toyota Innova 2020 (1.998 cc), brochure Kia Carnival 2.2D, và bảng tham khảo Vios 2019. Đang tải bản sao tài liệu công khai theo URL để hash/truy vết; chưa tạo dataset bổ sung hoặc huấn luyện/chấm Test. Tài liệu theo đời xe là suy luận cấu hình thị trường, không xác minh từng xe bằng VIN/đăng kiểm.

### Hoàn thành đợt tham chiếu đầu tiên

- Đã lưu 5 nguồn sử dụng: catalogue chính hãng Toyota Vios2023/2024, bài Toyota Việt Nam Corolla Cross2023, bài đại lý Toyota Innova2020, và bài thông số Toyota Vios2019 của Oto.com.vn (không phải hãng). URL/hash/nội dung tham chiếu tại `examples/engine_reference_rules_20261211.json`, bản chụp tại `data/references/vehicle_specs_20261211/`. Đã tra brochure Kia nhưng tải bản PDF từ carnival.kiavietnam.com.vn bị ConnectTimeout; không sử dụng nguồn Kia trong dữ liệu. Brochure Corolla Cross được tải nhưng chưa khẳng định năm áp dụng cụ thể nên không dùng để điền 2022.
- Đã thêm/chạy `scripts/enrich_engine_references_20261211.py`: dataset dẫn xuất `used-cars-v1-d35c47b5b4f3a7ac`, 39.431 development (Train32.564 / Validation6.867), quarantine1.564 giữ hash cũ. Bổ sung 25 dung tích thiếu (23 Train/2 Validation): Vios2019 13, Vios2023 2, Vios2024 5, Innova2020 1, Corolla Cross2023 4. Vios1496cc=1,496L; Innova1998cc=1,998L; Cross1798cc=1,798L. Chưa biết dung tích của 19.700 xe cần áp dụng.
- Quy tắc khớp chính xác brand/model/năm/trim/nhiên liệu/hộp số/xuất xứ và tiêu đề có model/năm/trim; tránh cờ mâu thuẫn/mơ hồ. `engine_capacity_origin=reference_inference`, `engine_reference_id`, cờ `engine_capacity_inferred_reference` và `engine_enrichments.csv` ghi quan sát/URL/hash trước-sau. Đây là suy luận theo cấu hình thị trường, giả định năm sản xuất tương ứng đời mẫu, không xác minh VIN/đăng kiểm; không suy ra giá/km/người bán và không điền xe không rõ trim. Đã phát hiện ví dụ title ghi 2016 trong khi year=2019 ở nhóm thiếu trim; không áp quy tắc theo năm mù quáng.
- Xác minh 39.431 observation khớp dataset cha; đúng25 khác ở dung tích/trạng thái/cờ, tất cả trường khác không đổi, chuyển đổi cc→lít đúng, log có thể đối chiếu, Test ID overlap0, quarantine và hash kết quả Test cũ không đổi. Đối chiếu 25 tiêu đề, năm xuất hiện độc lập và không có năm khác theo regex. Lệnh bổ sung chạy lại cho cùng dataset và summary SHA256 `f8e9714952bdaf5f7826d3c6f2db0cbfaf0fc53ec824b80355dcec27ab6e3956`.
- Chưa huấn luyện/chấm Test model trên bản này; dataset chỉ development đã xem, ledger mới chưa hoàn thành và Test độc lập mới chưa có. Cần tiếp tục tra tài liệu đúng đời/phiên bản trước khi mở rộng; rule engine inference phải được triển khai nhất quán ở thời điểm dự đoán hoặc được xem như giá trị suy luận thiếu chắc chắn. D:\DATA không thay đổi; code/README/checkpoint mới chưa commit/push.

### Current data assessment - 2026-12-11

- Read-only inventory of used-cars-v1-d35c47b5b4f3a7ac: 39,431 development observations; 19,700 applicable engine capacities, 17,895 trims, 19,037 seller types and 5,176 mileages missing. Electric capacity is not applicable for 1,604 observations.
- 1,564 observations remain quarantined; flags overlap and are reasons for review rather than proof of errors. The 25 reference-filled engine values are inferred, not individually verified; assess precision consistency.
- No new training or test evaluation. Historical test has been examined, the updated usage ledger is incomplete, and cleaning/enrichment rules still need consistent integration for future training and prediction. Protect historical test groups and obtain an independent holdout.

### Xử lý kilomet thiếu bằng trung vị — 2026-12-11

- Đã đối chiếu pipeline `car_price_ml/preprocessing.py`: sẵn có imputation trung vị fit trên phần Train thực tế, tạo feature `mileage_missing`, lưu tham số để predict; `mileage_per_year` được xử lý thiếu độc lập. Hai baseline giá trung vị không dùng kilomet. CV fit trung vị từng fold; refit có fit lại trên development. Không thay đổi code pipeline hoặc model cũ.
- Đã thêm/chạy `& '.\.venv\Scripts\python.exe' -m scripts.export_mileage_median_20261211`, xuất bảng đối chiếu tại `data/derived/used-cars-v1-d35c47b5b4f3a7ac-mileage-median/` từ dataset `used-cars-v1-d35c47b5b4f3a7ac`. Median từ 28.267 kilomet có sẵn trong Train là 62.000 km; điền hiển thị 4.297/32.564 Train và 879/6.867 Validation. Giữ nguyên `mileage`, `mileage_original`, status và cờ thiếu; cột `mileage_for_model` chỉ là ước lượng. Nguồn không bị ghi đè, các giá trị conflict/zero_unverified vẫn là thiếu.
- Khi chạy, script kiểm tra hash hai nguồn theo manifest, partition, ID/group không giao nhau, trạng thái kilomet và ghi hash output vào `summary.json`; đây là kiểm tra đầu vào khi tạo artifact, chưa chạy thêm test suite. Bảng chỉ để đối chiếu, không đưa làm đầu vào training vì cờ thiếu phải do pipeline xử lý trên dữ liệu gốc và median phải fit lại nếu split thay đổi. Đã cập nhật README hướng dẫn. Không huấn luyện hay đánh giá model; chưa có Test độc lập mới, ledger và thống nhất cleaning/inference vẫn cần xử lý trước lần train tiếp.

### Kiểm tra lại dữ liệu và kilomet — 2026-12-11

- Đã đọc và kiểm tra dataset `used-cars-v1-d35c47b5b4f3a7ac`: `verify_dataset` xác nhận fingerprint, observations/excluded và hash snapshot nguồn; đối chiếu thêm hash mọi artifact của dataset và hai bảng mileage. 39.431 mẫu = 32.564 Train + 6.867 Validation; 1.564 cách ly. Không giao observation/group giữa Train và Validation; không giao observation với quarantine hay group với Test trong split `group-a8b86ddc17b8a764`. Không loại trừ tin đăng lại khác group hoặc Test khác trong lịch sử.
- Kiểm tra toàn bộ mẫu: condition=used, số chỗ 4–9, giá dương hữu hạn, năm/tuổi khớp UTC+7, kilomet không âm hữu hạn hoặc thiếu, cờ thiếu khớp, kilomet conflict/zero_unverified không được dùng như quan sát, status xe điện là not_applicable; không thấy vi phạm ở các kiểm tra này. Không xác minh từng tin gốc.
- Fit `Preprocessor` từ 32.564 Train, lưu/tải state trong bộ nhớ, đối chiếu toàn bộ 39.431 dòng với bảng mileage: trung vị 62.000 km; 4.297 Train + 879 Validation được điền, indicator và chuẩn hóa khớp. Tập gốc vẫn thiếu 5.176 km, bảng dẫn xuất là view, không dùng làm đầu vào huấn luyện. Kết quả tổng hợp tại `reports/data_audit_20261211/current_data_validation.json`.
- Còn thiếu engine áp dụng 19.700, trim 17.895, seller 19.037; 412 cờ giá thấp và 1.564 mẫu cách ly cần rà. Đã gọi `check_usage` cho ledger mới nhất `usage-894f374f455145fc`: báo `Usage ledger is stale`, chưa thể xác nhận bảo vệ mọi Test lịch sử; cần dựng ledger mới, kiểm tra ứng viên đăng lại và sử dụng Test độc lập mới. Chưa fit model/chấm Test; quy tắc cleaning/inference mới vẫn chưa tích hợp đầy đủ. Không kết luận dữ liệu sạch tuyệt đối hoặc model chính xác.

### Dựng lại tập Test và nối quy tắc — 2026-12-11 (đang làm)

- Đã tạo split `group-3a65f6f44dbb8282` từ `used-cars-v1-d35c47b5b4f3a7ac`, seed42, Train32.564 / Validation4.496 / Test2.371, tại `data/partitions/group-3a65f6f44dbb8282-retrospective/`; `data/splits/group-3a65f6f44dbb8282.json` dùng được với `--split-id`. Test hồi cứu từ Validation trước đây, đã tham gia development nên KHÔNG độc lập. Có 2.255 cặp nghi trùng được gom cùng partition, không có bucket bị bỏ qua; không khẳng định tất cả các cặp là cùng xe. 6.970 group Test cũ từ split nguồn không có trong bộ này. Chưa chấm Test.
- Đang nối chính sách `feature_policy_20261211.py` có snapshot alias/tham chiếu vào preprocessing của model mới, prediction, CV và refit; model cũ không có policy dùng xử lý cũ. Script enrich dữ liệu dùng hàm chung; chưa chạy kiểm tra hồi quy các thay đổi code, cần rà tiếp trước khi công bố hoàn tất.
- Đã chạy `python -m car_price_ml build-usage` trong session nền, đang chờ kết quả. Nếu bị ngắt cần kiểm tra tiến trình/artifact, không giả định ledger được dựng xong. Tập Test độc lập đòi hỏi dữ liệu mới sau khi cố định chính sách, không tạo bằng cách xáo trộn dữ liệu đã dùng.

### Kết quả tiếp theo — 2026-12-11

- `build-usage` hoàn tất: `usage-eefa1dfd0c79d0fb`, 49.017 groups từ 23 dataset, 6 experiments, 1 holdout, không có xung đột group development/Test trong sổ. `check-usage --usage-id usage-eefa1dfd0c79d0fb --dataset-id used-cars-v1-d35c47b5b4f3a7ac --purpose development` trả allowed=true, blocked_group_count=0. Đây là theo group, không chứng minh không có xe đăng lại bằng ID khác; sổ cần dựng lại khi registry thay đổi.
- Xuất lại split `group-3a65f6f44dbb8282` tại `data/partitions/group-3a65f6f44dbb8282-retrospective-v3/`: cột `partition` ghi partition mới và `prior_partition` giữ partition trước khi chia. Các bản v1/v2 được giữ, dùng v3; script lặp lại việc nhóm các cặp nghi trùng qua partition đến khi không còn cặp theo quy tắc hiện có, không bỏ bucket nào. Vẫn là Test hồi cứu đã qua development, không phải Test mới độc lập. Không chấm Test.
- Đã nối code policy: model mới lưu snapshot alias/tham chiếu trong Preprocessor; Train, predict, CV, refit và baseline dùng cùng quy tắc; chỉ suy luận dung tích khi thiếu, đủ cấu hình và tiêu đề xác nhận model/trim/đúng một năm, không có cờ mâu thuẫn; model cũ không có policy giữ hành vi cũ. `scripts/enrich_engine_references_20261211.py` gọi cùng hàm policy. Đã cập nhật README. Chưa chạy kiểm thử hồi quy, chưa huấn luyện model mới và chưa xác minh kết quả dự đoán sau save/load; không khẳng định code đã nghiệm thu. Notebook Colab nhúng mã cũ, chưa cập nhật.
- Bước tiếp: người dùng có thể yêu cầu kiểm thử thay đổi code; trước khi dùng thực tế cần kiểm tra save/load, model cũ, từng rule và CV/refit. Muốn Test độc lập cần cố định model/chính sách rồi thu thập nhóm mới, loại nhóm đã thấy và ứng viên đăng lại; framework `freeze-holdout` hiện gắn với CV đã hoàn tất. Các thay đổi code và tài liệu chưa commit/push; `data/` bị Git bỏ qua.

### Huấn luyện dữ liệu mới — 2026-12-11 (đang chạy)

- Người dùng yêu cầu huấn luyện dataset `used-cars-v1-d35c47b5b4f3a7ac`, dùng split hồi cứu `group-3a65f6f44dbb8282`: Train32.564, Validation4.496, Test2.371. `check-usage` của `usage-eefa1dfd0c79d0fb` trả allowed=true, blocked_group_count=0 theo group; Test hồi cứu không độc lập và không được chấm trong train.
- Đang chạy session 5129, dùng Python venv: `python -m car_price_ml train --dataset-id used-cars-v1-d35c47b5b4f3a7ac --split-id group-3a65f6f44dbb8282 --usage-id usage-eefa1dfd0c79d0fb --seed 42 --max-iterations 500 --ridge 0.01 --min-category-count 50 --forest-estimators 20 --no-plots`, OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1; cấu hình bằng run cũ `20261211T092604_3c86b8ba`. Chưa có kết quả, cần đối chiếu artifact và trạng thái trước khi kết luận.

### Kết quả huấn luyện — 2026-12-11

- Lệnh train hoàn tất, run `20261211T154918_44c9e632`; model `saved_models/20261211T154918_44c9e632/bundle.json`, kết quả `experiments/20261211T154918_44c9e632/`. 32.564 Train, 4.496 Validation, 2.371 Test; Test chưa chấm. Bộ xử lý fit trên Train với 359 features, median mileage 62.000 km, lưu policy `20261211-v1`. Quá trình train có kiểm tra save/load và so khớp dự đoán Validation trước khi lưu artifact; chưa chạy test suite hoặc thử dự đoán thủ công.
- MAE Validation (triệu đồng): global median 499,723; grouped median 263,319; Linear Regression 366,403; Decision Tree 262,266; Random Forest 317,566. Decision Tree được chọn, RMSE 884,941 triệu, R² 0,5938; hơn grouped median khoảng 1,053 triệu (0,40%). Linear chưa hội tụ sau 500 bước và có 342 dự đoán Validation không dương. Đây là Validation hồi cứu đã được dùng trong phát triển, không phải Test độc lập; không so sánh trực tiếp điểm với run cũ khác split/dataset.
- Model/artifact và data bị Git bỏ qua. `usage-eefa1dfd0c79d0fb` là sổ trước lần fit, sẽ cũ sau khi thêm experiment; cần `build-usage` lại trước lần fit tiếp. Chính sách làm sạch đã nằm trong model nhưng Colab nhúng mã cũ chưa cập nhật; dữ liệu mới chưa được đẩy lên Colab. Cần đánh giá trên Test độc lập mới sau khi cố định model và chính sách; chưa thử các rule/CV/refit bằng kiểm thử riêng.

### Chạy ví dụ nhiều dòng xe — 2026-12-11

- Theo yêu cầu xem trực quan, đã chạy `scripts/visual_prediction_examples_20261211.py` với model `20261211T154918_44c9e632` trên 9 xe thuộc Validation đã dùng chọn model (không dùng Test). Chọn xe theo observation ID đầu tiên của mỗi dòng được chỉ định có đủ km/dung tích/nhiên liệu/hộp số/xuất xứ, không chọn theo giá hay sai số. File input ở `examples/visual_cars_20261211/`, kết quả và ID truy vết ở `reports/visual_predictions_20261211/`.
- Giá dự đoán qua API predict khớp dự đoán Validation đã lưu tới mức làm tròn VND cho cả 9 xe. Một số mẫu lệch nhiều: Accent 2022 giá rao 310 triệu dự đoán 661,15; Morning 2021 210 dự đoán 661,15; Fortuner 2019 768 dự đoán 409,07 triệu. Giá rao là dữ liệu nguồn, không khẳng định giao dịch hoặc chắc chắn đúng.
- Đối chiếu đường đi của Decision Tree: bốn xe về cùng lá 14.961 mẫu, bốn xe về cùng lá 8.094 mẫu; đường đi cả 9 ví dụ không chia theo mileage hay mileage_per_year. Do đó thay km riêng ở các ví dụ này không đổi lá/giá; cần cải thiện đặc trưng/mô hình và đánh giá bằng dữ liệu phù hợp, không suy luận hiệu năng thị trường chỉ từ 9 mẫu. Không chấm Test. Lần in đường đi đầu lỗi mã hóa cp1252 với tên tiếng Việt, đã chạy lại bằng PYTHONIOENCODING=utf-8 thành công.

### So sánh độ sâu Decision Tree — 2026-12-12 (đang làm)

- Người dùng yêu cầu thực nghiệm các độ sâu 4, 6, 8, 10 và 12 trên cùng bộ chia của run `20261211T154918_44c9e632`; đo Train/Validation, phân tích 9 xe ví dụ, không chấm Test. Đang dựng lại usage ledger vì lần fit gần nhất đã thêm experiment; session 95395. Sau đó đối chiếu nhóm Train/Validation với tất cả nhóm Test được bảo vệ trước khi fit; chưa có kết quả.
- `build-usage` xong `usage-2c892337d07702bd` (7 experiments, 9.628 test_reserved); nhóm Test hồi cứu đã từng là development nên có xung đột vai trò trong lịch sử, không coi là Test độc lập. Đang chạy `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m scripts.compare_tree_depths_20261212 --usage-id usage-2c892337d07702bd`, session 63012; đã qua preflight nhóm Test và đối chiếu preprocessing Train. Độ sâu 4 MAE Validation tạm thời 340,023 triệu; còn các độ sâu khác, chưa kết luận.

### Kết quả so sánh độ sâu — 2026-12-12

- Đã chạy xong `scripts/compare_tree_depths_20261212.py --usage-id usage-2c892337d07702bd`. Giữ cố định split `group-3a65f6f44dbb8282`, 32.564 Train/4.496 Validation, preprocessor fit lại trên Train khớp chính xác snapshot run nguồn, chỉ thay `max_depth` và không chấm 2.371 Test. Kiểm tra nhóm Train/Validation không giao Test bảo vệ và mọi group Test nguồn được ledger bảo vệ; ledger ghi 2.371 nhóm Test hồi cứu từng là development. So lại dự đoán depth8 với model nguồn và load lại từng model: khớp.
- MAE Train/Validation, triệu đồng theo depth: 4=327,142/340,023; 6=274,670/289,296; 8=236,634/262,266; 10=201,964/234,439; 12=165,680/201,245. Validation RMSE depth12=850,451 triệu, R²=0,6248; 12 là tốt nhất trong 5 độ sâu trên cùng Validation, không phải chứng minh Test mới hay kết quả thị trường. Validation nhóm giá từ 1 tỷ còn MAE 541,95 triệu/836 mẫu.
- Depth12 dùng mileage hoặc mileage_per_year trên đường đi của 363/4.496 Validation (8,07%), depth8 là 98 (2,18%); không có đường đi theo km trong 9 ví dụ, một số xe tiếp tục dự đoán giống nhau. Model thử chưa được chọn thay model mặc định và không có run-id CLI; file trees/preprocessing lưu tại `reports/tree_depth_comparison_20261212/` cùng metrics, dự đoán, biểu đồ và hash. Validation đã dùng chọn cấu hình, cần model cố định và Test độc lập mới để kết luận.
- Matplotlib không ghi được cache mặc định ngoài workspace, tự dùng thư mục tạm và vẫn tạo `depth_mae.png`; không có lỗi khi tạo báo cáo. Không huấn luyện thêm hoặc chấm Test. Các file code/báo cáo chưa commit/push; `data/`, `saved_models/`, `experiments/` bị Git bỏ qua.

### So sánh độ sâu lẻ — 2026-12-12 (đang làm)

- Người dùng yêu cầu chạy độ sâu lẻ. Đã chuẩn bị `scripts/compare_tree_odd_depths_20261212.py` dùng lại cùng engine so sánh, thử 5, 7, 9, 11, 13, 15; giữ split, seed và tham số khác như lần trước, kiểm tra usage ledger và không chấm Test. Chưa chạy và chưa có kết quả.
- Đã khởi chạy `python -m scripts.compare_tree_odd_depths_20261212 --usage-id usage-2c892337d07702bd`, session 77584; preflight và kiểm tra tái lập preprocessing đã qua, độ sâu 5 có MAE Validation tạm 313,276 triệu. Đang tiếp tục.

### Kết quả độ sâu lẻ — 2026-12-12

- Chạy hoàn tất các depth 5, 7, 9, 11, 13, 15, cùng dataset/split/seed/preprocessing/parameters như độ sâu chẵn và giữ Test riêng. MAE Train/Validation triệu VND: 5=299,590/313,276; 7=254,713/273,332; 9=215,152/244,922; 11=186,094/218,578; 13=151,576/186,590; 15=127,625/163,864. Depth15 tốt nhất trong các mức 4–15 đã thử; RMSE Validation 816,919 triệu, R² 0,6538, giảm MAE khoảng 18,6% so với depth12. Validation đã dùng chọn cấu hình nên không phải đánh giá độc lập.
- Depth15 sử dụng mileage hoặc mileage_per_year trên đường đi của 755/4.496 mẫu Validation (16,8%); độ sâu 12 là 363 (8,1%). 8/9 ví dụ cũ vẫn không có kilomet trên đường đi; Accent và Morning vẫn về cùng lá 545,542 triệu dù giá rao 310/210. Nhóm giá từ 1 tỷ còn MAE khoảng 399 triệu trên 836 mẫu. Không có thay đổi model CLI mặc định, không chấm Test và chưa có Test độc lập mới.
- Kết quả, model thử và đồ thị tại `reports/tree_odd_depth_comparison_20261212/`, script wrapper `scripts/compare_tree_odd_depths_20261212.py`. Mỗi model thử đã được lưu/tải và so dự đoán Validation; preprocessing fit Train tái lập snapshot run nguồn. Lưu policy/hash và ledger như kỳ thử chẵn. `MPLCONFIGDIR` đặt vào `experiments/.matplotlib` để cache nằm trong workspace.

### So sánh độ sâu 14, 16, 17, 18 — 2026-12-12 (đang làm)

- Người dùng yêu cầu thử thêm bốn độ sâu. Đã chuẩn bị `scripts/compare_tree_14_16_17_18_20261212.py` dùng cùng engine, dataset, split và preflight ledger; chưa chạy, chưa chấm Test.
- Đã chạy lệnh wrapper với `--usage-id usage-2c892337d07702bd`, BLAS một thread, session 40300. Đang chờ kết quả.

### Kết quả độ sâu 14, 16, 17, 18 — 2026-12-12

- Hoàn thành `scripts/compare_tree_14_16_17_18_20261212.py --usage-id usage-2c892337d07702bd`. Cùng dataset, seed, split và preprocessing Train như các lượt so sánh; preflight bảo vệ Test và kiểm tra fit lại preprocessing đạt. Lưu/tải từng model và so sánh dự đoán Validation thành công; không chấm Test.
- MAE Train/Validation triệu đồng: depth14=138,258/176,706; depth16=119,089/156,281; depth17=113,343/153,241; depth18=104,869/146,362. Depth18 RMSE Validation 810,490 triệu, R² 0,6593, tốt nhất theo MAE trong các depth 4–18 đã thử; Validation đã dùng lựa chọn nhiều lần và không phải đánh giá độc lập.
- Depth18 có 1.191/4.496 đường dự đoán Validation dùng kilomet hoặc kilomet/năm (~26,5%), tăng so với depth15 là 755 (~16,8%). Tám trong chín mẫu ví dụ vẫn không đi qua nhánh km. Accent 2022 và Morning 2021 vẫn có cùng dự đoán 477,59 triệu trong khi giá rao 310/210 triệu; nhóm từ 1 tỷ có MAE 354,4 triệu/836 mẫu. Khoảng cách MAE Train/Validation depth18 khoảng 41,49 triệu, cần dữ liệu độc lập để đánh giá khả năng tổng quát.
- Báo cáo, mẫu, preprocessing và model thử tại `reports/tree_depth_14_16_17_18_20261212/`; model CLI mặc định chưa thay. Không huấn luyện thêm hoặc chấm Test; Test hồi cứu đã có lịch sử development, cần Test độc lập mới.

### Tăng độ sâu từng bước — 2026-12-12 (đang làm)

- Người dùng yêu cầu tiếp tục tăng độ sâu, bước 1. Đã tạo `scripts/compare_tree_step1_20261212.py`: thử từ 19 đến tối đa 30; giữ dataset/split/preprocessing/seed như trước, bảo vệ Test. Quy tắc dừng thử nghiệm: ba mức liên tiếp không cải thiện MAE Validation ít nhất 100.000 đồng so với mức tốt nhất đã được ghi nhận; ngưỡng này chỉ là tiêu chí dừng thực dụng, không có ý nghĩa thống kê. Nếu đến 30 vẫn cải thiện, báo rõ chưa tìm điểm tối ưu. Script lưu progress từng mức vào `reports/tree_depth_step1_20261212/progress.json`; chưa chạy.
- Đã chạy wrapper với `--usage-id usage-2c892337d07702bd`, BLAS một thread, session 71968; đang chờ mức đầu tiên. Nếu ngắt, đọc progress và từng manifest trước khi khôi phục.
- Tiến độ session 71968: depth19–24 hoàn thành, MAE Validation lần lượt 143,187; 137,931; 133,166; 129,491; 126,672; 123,783 triệu; đang tiếp tục depth25 trở đi. Progress/metadata cho từng mức đã lưu. Chưa chấm Test.
- Tiếp tục depth25–28: MAE Validation lần lượt 122,490; 121,318; 118,913; 117,286 triệu. Session 71968 đang chạy đến tối đa depth30; progress từng mức đã lưu, chưa chấm Test.

### Kết quả tăng độ sâu từng bước — 2026-12-12

- `scripts/compare_tree_step1_20261212.py --usage-id usage-2c892337d07702bd` hoàn tất depth19–30 với cùng split, policy, seed và tham số; kiểm tra ledger/preprocessing và lưu-tải từng model khớp Validation. Không chấm Test; Test hồi cứu đã qua development. Lý do dừng: đạt giới hạn thực dụng depth30, không phải điều kiện ba mức không cải thiện; chưa xác định độ sâu tối ưu.
- MAE Train/Validation triệu VND: 19=98,440/143,187; 20=91,822/137,931; 21=85,655/133,166; 22=80,001/129,491; 23=75,374/126,672; 24=70,711/123,783; 25=67,525/122,490; 26=64,825/121,318; 27=61,877/118,913; 28=59,782/117,286; 29=56,368/115,174; 30=54,546/114,938. Depth30 RMSE Validation 800,309 triệu, R² 0,6678; depth29 RMSE 800,111 triệu nên RMSE không giảm ở bước cuối.
- Depth30 có 3.592/4.496 đường Validation dùng kilomet hoặc kilomet/năm (79,9%); 7/9 ví dụ có nhánh kilomet. Chênh MAE Validation−Train tăng lên 60,392 triệu (depth18 khoảng 41,493), không đủ chứng minh quá khớp nhưng cần kiểm tra độc lập. MAE Validation nhóm từ 1 tỷ là 332,816 triệu/836 mẫu. Chọn mô hình theo Validation đã sử dụng nhiều lần có nguy cơ lạc quan; phải dùng dữ liệu Test độc lập mới sau khi cố định cấu hình.
- Kết quả và biểu đồ tổng hợp ở `reports/tree_depth_step1_20261212/metrics.csv` và `depth_mae.png`, model/số liệu mỗi depth ở thư mục con. Model CLI mặc định chưa thay; tập Test chưa chấm; code và report chưa commit/push. `progress.json` ghi đủ 12 mức, stop_reason=`depth_limit_30`.

### Thử thêm độ sâu từng bước từ 31 — 2026-12-12 (đang làm)

- Người dùng yêu cầu tiếp tục thử nghiệm theo ngữ cảnh tăng độ sâu từng mức. Đã chuẩn bị `scripts/compare_tree_step1_31_45_20261212.py`, tham chiếu depth30 và thử 31–45; cùng ledger/split/pipeline, dừng sau 3 mức liên tiếp không giảm MAE Validation ít nhất 100.000 đồng so với mốc tốt nhất đã ghi nhận, hoặc khi đạt 45. Điều kiện dừng là quy ước kỹ thuật, không phải bằng chứng thống kê; không chấm Test. Chưa chạy.
- Đã chạy script với `--usage-id usage-2c892337d07702bd`, session 50274, BLAS một thread; đang xử lý depth31. Tiến độ lưu tại `reports/tree_depth_step1_31_45_20261212/progress.json`.
- Session 50274 hoàn thành depth31–33 với MAE Train/Validation lần lượt 52,526/114,321; 50,851/113,640; 49,716/113,325 triệu, tiếp tục depth34. Các output từng mức đã lưu; Test chưa chấm.
- Tiếp tục depth34–35: MAE Validation 112,571 và 112,463 triệu; mức cải thiện 35 so với 34 khoảng 108.000 đồng, vừa vượt ngưỡng dừng. Session 50274 đang tiếp tục; progress và model từng depth đã lưu.
- Depth36–37 hoàn thành, MAE Train/Validation tương ứng 45,908/111,917 và 44,826/110,813 triệu. Session 50274 đang chạy tiếp; trạng thái từng mức lưu ở progress.json, Test chưa chấm.
- Depth38–39 hoàn thành: MAE Train/Validation lần lượt 43,837/110,306 và 43,175/109,941 triệu; session 50274 tiếp tục. Test chưa chấm.
- Depth40–41 có MAE Validation 109,547 và 109,552 triệu: độ sâu 41 không cải thiện, bộ đếm dừng 1/3. Session 50274 tiếp tục; progress và model đã lưu.
- Depth42 MAE Train/Validation 41,385/109,293 triệu; cải thiện so với depth40 nên bộ đếm dừng về 0. Session 50274 tiếp tục depth43–45.

### Kết quả độ sâu 31–45 — 2026-12-12

- Session 50274 hoàn tất đủ depth31–45, dừng vì đạt giới hạn 45, không đạt điều kiện ba mức không cải thiện; chưa xác định tối ưu. Cùng dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, seed42, preprocessor fit Train và ledger `usage-2c892337d07702bd`; model mỗi mức lưu/tải khớp Validation, không chấm Test.
- MAE Train/Validation triệu VND: 31=52,526/114,321; 32=50,851/113,640; 33=49,716/113,325; 34=48,264/112,571; 35=47,054/112,463; 36=45,908/111,917; 37=44,826/110,813; 38=43,837/110,306; 39=43,175/109,941; 40=42,501/109,547; 41=42,061/109,552; 42=41,385/109,293; 43=40,880/108,883; 44=40,386/108,875; 45=39,924/108,591. Depth45 RMSE Validation 798,917 triệu, R² 0,6689, giảm MAE ~5,5% so với depth30; MAE Validation−Train ~68,667 triệu. Tập Validation đã dùng chọn cấu hình nhiều lần, không suy ra sai số độc lập.
- Depth45 có 4.172/4.496 (~92,8%) đường đi Validation dùng kilomet hoặc kilomet/năm; không đảm bảo bất kỳ thay đổi km nào cũng đổi dự đoán. MAE nhóm giá từ 1 tỷ: 328,306 triệu/836 mẫu. Kết quả, mô hình thử, `metrics.csv` và biểu đồ tại `reports/tree_depth_step1_31_45_20261212/`; model mặc định chưa thay, Test hồi cứu chưa chấm và Test độc lập mới chưa có. Lưu code wrapper và điểm neo, chưa commit/push.

### Tiếp tục độ sâu 46–60 — 2026-12-12 (đang làm)

- Người dùng yêu cầu tiếp tục thử nghiệm, theo ngữ cảnh tiếp tục tăng độ sâu bước 1. Đã chuẩn bị `scripts/compare_tree_step1_46_60_20261212.py`, so với depth45, giữ cùng data, split, tham số và ledger. Dừng sau ba mức liên tiếp không cải thiện MAE Validation ít nhất 100.000 đồng so với mốc cải thiện trước, hoặc ở depth60; đây là quy ước dừng, không phải kiểm định thống kê. Không chấm Test; chưa chạy.
- Đã chạy wrapper với ledger `usage-2c892337d07702bd`, BLAS một thread, session 29208; đang chờ kết quả depth46. Tiến độ được lưu ở `reports/tree_depth_step1_46_60_20261212/progress.json`.
- Depth46/47 MAE Train 39,506/39,075 và Validation 108,743/108,598 triệu, không cải thiện so với mốc depth45=108,591 triệu; bộ đếm dừng 2/3. Session 29208 đang xử lý depth48.
- Depth48/49 MAE Train 38,607/38,229 và Validation 108,158/107,794 triệu; depth50 Train 37,910 / Validation 107,964 triệu, bộ đếm chưa cải thiện 1/3 so với mốc 49. Session 29208 tiếp tục; Test chưa chấm.

### Kết quả độ sâu 46–52 — 2026-12-12

- Session 29208 đã hoàn thành, dừng tại depth52 theo quy tắc ba mức liên tiếp không cải thiện 100.000 đồng so với mốc tốt nhất. MAE Train/Validation triệu: 46=39,506/108,743; 47=39,075/108,598; 48=38,607/108,158; 49=38,229/107,794; 50=37,910/107,964; 51=37,655/107,958; 52=37,491/107,911. Depth49 tốt nhất trong các mức thử; RMSE Validation 798,478 triệu, R² 0,6693. Cải thiện so với depth45 khoảng 0,797 triệu MAE; Validation đã dùng nhiều lần, không kết luận chắc chắn model tốt hơn trên xe mới.
- Đã kiểm tra preprocessor fit Train và save/load từng model, không chấm Test. 4.186/4.496 đường Validation ở depth49 có kilomet/km năm; MAE nhóm giá >=1 tỷ 326,839 triệu/836 mẫu. Báo cáo, biểu đồ và model thử tại `reports/tree_depth_step1_46_60_20261212/`, model mặc định chưa thay, Test độc lập mới chưa có. Script `scripts/compare_tree_step1_46_60_20261212.py` và báo cáo chưa commit/push.

### Chạy lại Linear Regression — 2026-12-12 (đang làm)

- Người dùng yêu cầu chạy thử Linear Regression. Chuẩn bị `scripts/run_linear_20261212.py` tái lập cấu hình run `20261211T154918_44c9e632` trên dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, kiểm tra ledger và preprocessing chỉ fit Train; không chấm Test. Chưa có kết quả.

### Kết quả chạy lại Linear Regression — 2026-12-12

- Chạy thành công `python -m scripts.run_linear_20261212` với OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1. Dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, ledger `usage-2c892337d07702bd`; Train 32.564, Validation 4.496; 2.371 Test không chấm. Cấu hình run cũ: learning rate 0,03, 500 bước, ridge 0,01; preprocessing chỉ fit Train và khớp snapshot. Kết quả Validation khớp model run cũ; lưu và tải lại model cho dự đoán khớp.
- MAE Train 369,443 triệu và Validation 366,403 triệu; RMSE Validation 1.112,576 triệu, R² 0,3579. Có 342 dự đoán Validation không dương; chưa hội tụ sau 500 bước. Đây là chạy lại cấu hình cũ, chưa tối ưu Linear; Validation đã dùng lựa chọn, Test hồi cứu không độc lập.
- Artifact tại `reports/linear_regression_20261212/`: summary, model, preprocessing và prediction Validation. Model thử không thay model CLI mặc định; script và report chưa commit/push. Bước tiếp: nếu người dùng yêu cầu, thử tăng số bước và tuning hợp lý chỉ trên Train/Validation, sau đó đánh giá độc lập bằng dữ liệu mới.

### Điều chỉnh Linear Regression — 2026-12-12 (đang làm)

- Theo yêu cầu thử điều chỉnh, đã chuẩn bị `scripts/tune_linear_20261212.py`: 4 cấu hình 3.000 bước, ridge 0,01 hoặc 0,001, dự đoán giá gốc hoặc log(giá triệu đồng); cùng Train/Validation, fit preprocessing trên Train, kiểm tra ledger, không chấm Test. Chưa chạy, chưa có kết quả; lưu từng mô hình, dự đoán và progress trong `reports/linear_tuning_20261212/`.

- Đã khởi chạy `python -m scripts.tune_linear_20261212` với OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, session 24404. Hai cấu hình giá gốc 3.000 bước đã hoàn tất: ridge 0,01 MAE Validation 333,177 triệu, ridge 0,001 là 307,751 triệu; cả hai chưa hội tụ. Đang chạy các cấu hình log; xem progress.json nếu bị ngắt.

### Kết quả điều chỉnh Linear Regression — 2026-12-12

- `python -m scripts.tune_linear_20261212` hoàn thành bốn cấu hình trên dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282` và ledger `usage-2c892337d07702bd`. Fit preprocessing chỉ trên 32.564 Train khớp snapshot; đánh giá 4.496 Validation, không chấm 2.371 Test hồi cứu. Từng model đã lưu và tải lại đối chiếu dự đoán; không chạy test suite.
- 3.000 bước, learning rate 0,03: giá gốc/ridge 0,01 MAE Validation 333,177 triệu; giá gốc/ridge 0,001 là 307,751 triệu; log giá triệu/ridge 0,01 là 227,506 triệu; log/ridge 0,001 là 199,796 triệu. Tất cả chưa hội tụ theo ngưỡng gradient 1e-6. Model log/ridge 0,001: Train MAE 197,943 triệu, Validation RMSE 1.062,292 triệu, R² 0,4146, không có giá âm/0; nhóm >=1 tỷ MAE 730,53 triệu trên 836 mẫu. Hàm loss log khác hàm loss giá gốc, không so sánh trực tiếp loss; so MAE/RMSE sau chuyển về VND.
- Artifacts tại `reports/linear_tuning_20261212/summary.json`, `progress.json`, `preprocessing.json`, các model và prediction Validation. Log model lưu kèm target_transform và cần exp rồi nhân 1 triệu khi suy luận; chưa tích hợp CLI hoặc thay model mặc định. Validation đã dùng chọn nhiều lần nên kết quả có thể lạc quan; cần Test độc lập mới sau khi cố định mô hình. Script/report chưa commit/push.

### Tiếp tục điều chỉnh Linear Regression — 2026-12-12 (đang làm)

- Người dùng yêu cầu tiếp tục thử nghiệm. Chuẩn bị `scripts/tune_linear_more_20261212.py` dùng cùng engine và split: log giá, 6.000 bước, ridge 0,001 / 0,0001 / 0; cùng Train/Validation, kiểm tra ledger, không chấm Test. Chưa chạy. Lưu từng model và progress tại `reports/linear_tuning_more_20261212/`.

- Đã khởi chạy `python -m scripts.tune_linear_more_20261212` với OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, session 44389. Theo dõi progress.json; chưa hoàn thành.

- Session 44389: cấu hình log, ridge 0,001, 6.000 bước xong, MAE Validation 184,205 triệu, chưa hội tụ; các cấu hình ridge 0,0001 và 0 còn đang chạy.

### Kết quả tiếp tục điều chỉnh Linear Regression — 2026-12-12

- `python -m scripts.tune_linear_more_20261212` hoàn tất 3 cấu hình log giá / 6.000 bước, learning rate 0,03; cùng dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282` và ledger `usage-2c892337d07702bd`, Train 32.564 / Validation 4.496, không chấm 2.371 Test hồi cứu. Preprocessing fit Train khớp snapshot; từng model lưu/tải lại đối chiếu dự đoán.
- MAE Train/Validation triệu: ridge 0,001 = 182,073 / 184,205; ridge 0,0001 = 175,498 / 177,857; ridge 0 = 174,790 / 177,137. Tất cả chưa hội tụ theo ngưỡng 1e-6. Ridge 0 tốt nhất trên Validation lần này: RMSE 1.051,615 triệu, R² 0,4264, không có dự đoán không dương; MAE các nhóm giá dưới 500 triệu / 500 triệu đến dưới 1 tỷ / từ 1 tỷ: 53,63 / 94,13 / 648,77 triệu (2.234 / 1.426 / 836 mẫu). Không chứng minh Ridge 0 tốt hơn trên dữ liệu mới; Validation đã sử dụng lặp lại, Test hồi cứu không độc lập.
- Artifacts `reports/linear_tuning_more_20261212/summary.json`, progress, preprocessing, model và prediction; wrapper `scripts/tune_linear_more_20261212.py`, engine `scripts/tune_linear_20261212.py`. Model thử dùng log, chưa tích hợp CLI hoặc thay model mặc định; chưa commit/push. Bước sau cần dữ liệu Test độc lập mới sau khi cố định mô hình; muốn thử thêm phải xét đánh giá ngoài mẫu, không chỉ tăng số bước.

### Rà soát dữ liệu D:\DATA — 2026-12-12 (đang làm)

- Người dùng yêu cầu rà soát dữ liệu sẵn có tại D:\DATA để tìm tập Test ứng viên. Giữ nguồn chỉ đọc; đang lập danh mục các dataset observations, CSV processed và raw all_sources, đối chiếu nguồn/ID với ledger `usage-2c892337d07702bd`. Chưa kết luận mẫu độc lập, không fit hoặc chấm Test.

### Kết quả rà soát D:\DATA — 2026-12-12

- Đã chạy `python -m scripts.audit_data_available_20261212` và `python -m scripts.audit_data_available_excluded_20261212` (kết quả cuối `exclusion_review_v2.json`), chỉ đọc D:\DATA, không fit/chấm Test. Báo cáo `reports/data_availability_audit_20261212/README.md`; kiểm 12 observations dataset theo manifest, 17 CSV processed có source/listing_id, raw/all_sources.csv; so với ledger `usage-2c892337d07702bd`, 49.017 danh tính. 12 hash observations khớp manifest; đối chiếu thêm tất cả observations/excluded của data/ml và excluded nguồn cefc theo hash.
- Dataset cefc 48.664 mẫu đều đã có trong ledger. Trong tất cả 12 dataset có 25 danh tính không có trong ledger, cả 25 đều bị loại ở cefc do invalid_record và price_needs_review. Raw 64.501 danh tính, 15.484 không có trong ledger, cả 15.484 có trong excluded cefc; 6.194 trong số này chỉ có lý do seats_unknown, có thể rà tiếp nguồn số chỗ sau khi cố định mô hình/quy tắc, chưa phải Test hợp lệ. Các lý do khác/đồng thời lưu ở JSON. Match ID không phát hiện hết đăng lại, EDA/hoạt động ngoài repo chưa xác minh; chưa xác nhận được Test độc lập.
- Kiểm tra usage trên toàn bộ dataset d35 trả allowed=false, blocked_group_count=2.371 do Test hồi cứu nằm trong dataset; các lần fit trước kiểm tra riêng Train/Validation. Không dùng toàn bộ dataset làm development. Script và report chưa commit/push. Bước tiếp nếu được yêu cầu: audit 6.194 tin seats_unknown, bổ sung số chỗ theo nguồn phù hợp, kiểm tra trùng, lịch sử và khả năng dùng làm tập đánh giá trước khi chấm; cần bảo toàn nguồn và tiền xử lý cố định.

### Rà 6.194 tin thiếu số chỗ — 2026-12-12 (đang làm)

- Người dùng yêu cầu rà nhóm 6.194 tin chỉ có lý do `seats_unknown` và không có danh tính trong ledger. Đang đối chiếu thông tin nhận dạng, mức độ đầy đủ theo hãng/model/năm/phiên bản và dấu hiệu tin đăng lại với các quan sát đã ghi; không dùng giá/sai số để chọn, không tự điền số chỗ và không chấm Test. Nguồn D:\DATA chỉ đọc. Chưa có kết quả.

### Kết quả rà 6.194 tin thiếu số chỗ — 2026-12-12

- Đã chạy `scripts.audit_missing_seats_20261212`, `scripts.summarize_missing_seats_20261212` và `scripts.audit_seat_source_hints_20261212`; kết quả tại `reports/missing_seats_audit_20261212/README.md` và các CSV/JSON. Nguồn D:\DATA chỉ đọc; hash observations/excluded khớp manifest, raw khớp hash lần rà trước, đủ 6.194 danh tính riêng. Không dùng giá để chọn, không chấm/fit model, không tự gán seats; tiêu đề/trang liên kết có thể chứa giá.
- Nguồn Chợ Tốt 5.655, Oto 538, Bonbanh 1. Hãng/model/năm không rỗng 6.193; trường trim trống 6.038; xuất xứ trống hoặc đang cập nhật 4.224. 2.299 tin trùng bộ hãng/model/năm/km/fuel/transmission với lịch sử, chỉ là tín hiệu yếu, 0 trùng URL ảnh chính, chưa rà ảnh khác. 42 tiêu đề có từ khóa số chỗ, trong đó 37 có số 4–9, 5 ngoài khoảng. Mô tả raw 62 có gợi ý, 23 nhắc 4–9, 42 ngoài khoảng, 7 có nhiều số, các nhóm giao; không tự xác nhận, 1 mẫu có tập số title/description khác. Chợ Tốt có carseats trống 4.630, Khác 1.025.
- km zero_unverified 264, conflict 229, low_review 330, high_annual_review 15, high_young_review 8, missing 1; còn lại observed/observed_young. Lần thống kê nhanh ban đầu lỗi in cp1252, đã chạy lại với PYTHONIOENCODING=utf-8. Chưa có Test độc lập, regex bỏ sót và ghép theo thuộc tính dễ nhầm; không dùng unmatched như chứng minh không trùng. Bước tiếp: nếu người dùng muốn bổ sung, đặt chính sách trước và rà nguồn gốc đời/phiên bản, xác định seats từ tiêu đề/mô tả gốc có bằng chứng hoặc tài liệu đúng cấu hình, đối chiếu đăng lại và lịch sử; không quyết định theo giá hay kết quả dự đoán. Script/report chưa commit/push.

### Chuẩn bị tập Test chờ — 2026-12-12 (đang làm)

- Người dùng yêu cầu xử lý 6.194 tin thành tập Test nhưng chưa dùng. Đã bắt đầu bổ sung registry `data/reserved_tests` vào usage ledger, cùng kiểm tra chặn group dành riêng tại Train/CV/refit; thay đổi code chưa được kiểm tra. Đang chuẩn bị snapshot ứng viên theo bằng chứng số chỗ, cách ly tin thiếu căn cứ/nghi trùng, không dự đoán hay chấm. Nhóm nguồn là dữ liệu lịch sử đã được rà tổng hợp nên không khẳng định Test tương lai/độc lập hoàn toàn.

- Đã tạo registry `data/reserved_tests/reserved-seats-20261212-v1`: dành riêng toàn bộ 6.194 group, 22 tin Test ứng viên theo khai báo tiêu đề chưa xác minh độc lập, 6.172 tin tạm hoãn. Chưa chấm Test, chưa dựng lại ledger; code guard Train/CV/refit mới sửa chưa kiểm tra. Tiếp theo dựng usage ledger, kiểm tra tính nhất quán snapshot và chặn group, ghi hạn chế và hướng dẫn.

- Đã chạy `python -m car_price_ml build-usage` trong session 9659; đang chờ kết quả, chưa xác nhận ledger mới. Báo cáo tạm `reports/reserved_test_20261212.md`; không chấm hay fit. Nếu phiên ngắt, kiểm tra tiến trình và registry trước khi tiếp tục.

### Kết quả chuẩn bị Test ứng viên — 2026-12-12

- Đã chạy `python -m scripts.reserve_missing_seats_20261212` tạo `data/reserved_tests/reserved-seats-20261212-v1/`: 6.194 group dành riêng; `test_candidates.csv` 22 tin tạm chọn (seat do người đăng khai trong tiêu đề, chưa xác minh từ hãng/giấy tờ); `deferred.csv` 6.172 tin cần rà, `changes.csv`, `policy.json` và manifest/hash. Chỉ chọn tạm tin used có claim seats 4–9 duy nhất, xác nhận tên hãng/model theo tiêu đề, không có mâu thuẫn đã bắt, và không có dấu hiệu trùng theo quy tắc so khớp; không chọn theo giá trị giá hay dự đoán, có dùng cờ chất lượng giá. Không huấn luyện/chấm Test.
- Kiểm tra integrity bằng `load_reserved_candidates`: hash artifacts khớp, 6.194 group duy nhất, 22+6.172 bao phủ không giao, 22 used và seats 4–9, manifest evaluated=false. `build-usage` session 9659 đã hoàn tất ledger `usage-7bf66f6aea83b7af`; đối chiếu 6.194/6.194 groups có role test_reserved từ registry. `check_usage` dataset d35 cho development vẫn allowed=false, 2.371 group Test hồi cứu cũ. Ledger cũ stale sau khi registry thay đổi.
- Đã mở rộng `car_price_ml/usage.py` và guard registry ở train/CV/refit; chỉ kiểm tra integrity và ledger thực tế, chưa chạy test suite/kiểm thử hồi quy các đường huấn luyện. Custom script ngoài các đường này có thể không dùng guard. Tập 22 là ứng viên hồi cứu, có thể thiên lệch và chưa xác nhận độc lập/đủ lớn; file chưa tích hợp CLI holdout và chưa khóa lựa chọn mô hình cuối. Báo cáo `reports/reserved_test_20261212.md`. Bước tiếp: rà tay 22 khai báo số chỗ và trùng, rà tiếp 6.172 tin, chốt model/policy trước khi đánh giá, hoặc thu thập Test mới. Mọi thay đổi chưa commit/push; D:\DATA không chỉnh sửa.

### Tiếp tục Linear Regression sau khi dành riêng Test — 2026-12-12 (đang làm)

- Theo yêu cầu, chuẩn bị `scripts/tune_linear_12000_20261212.py`: log giá, 12.000 bước, ridge 0 và 0,0001, learning rate 0,03; dùng dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282` và ledger mới `usage-7bf66f6aea83b7af`. Kiểm tra group Train/Validation không thuộc registry 6.194 tin và không giao Test trong ledger; không chấm Test hồi cứu hay Test ứng viên. Chưa chạy.

- Đã khởi chạy `python -m scripts.tune_linear_12000_20261212` với OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, session 21301. Theo dõi `reports/linear_tuning_12000_20261212/progress.json`; chưa có kết quả.

- Session 21301 đã hoàn thành log giá, ridge 0, 12.000 bước: MAE Validation 163,821 triệu, chưa hội tụ. Đang chạy ridge 0,0001; tiến độ và model đã lưu, Test chưa chấm.

### Kết quả Linear Regression 12.000 bước — 2026-12-12

- Session 21301 hoàn thành `python -m scripts.tune_linear_12000_20261212`. Dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, ledger `usage-7bf66f6aea83b7af`; kiểm tra registry 6.194 nhóm dành riêng, Train 32.564 / Validation 4.496, không dự đoán hay chấm Test hồi cứu hoặc Test ứng viên. Preprocessor fit trên Train tái lập snapshot cũ; lưu/tải lại từng model so khớp dự đoán Validation.
- Log giá, learning rate 0,03, 12.000 bước: ridge 0 có MAE Train/Validation 163,015/163,821 triệu, RMSE Validation 1.043,792 triệu, R² 0,4349; ridge 0,0001 MAE Train/Validation 163,926/164,707 triệu, RMSE 1.044,286 triệu, R² 0,4343. Cả hai chưa hội tụ, không có dự đoán không dương. Ridge 0 Validation nhóm dưới 500 triệu / 500 triệu–dưới 1 tỷ / từ 1 tỷ lần lượt 49,73 / 89,18 / 596,02 triệu trên 2.234 / 1.426 / 836 mẫu. So 6.000 bước ridge 0 MAE Validation 177,137 triệu, giảm 13,316 triệu (~7,5%), cùng dataset và split.
- Kết quả `reports/linear_tuning_12000_20261212/summary.json`, model/prediction và preprocessing cùng thư mục; wrapper `scripts/tune_linear_12000_20261212.py`. Chưa thay model CLI mặc định; log model cần exp và đổi triệu sang VND. Validation đã dùng lặp lại, không suy ra hiệu năng độc lập; Test ứng viên chỉ 22, chưa được đánh giá. Script/report chưa commit/push.

### Thử tốc độ học Linear Regression — 2026-12-12 (đang làm)

- Người dùng yêu cầu thử tiếp. Chuẩn bị `scripts/tune_linear_rates_20261212.py` chạy log giá, ridge 0, 12.000 bước, learning rate 0,06 và 0,12 so với mốc 0,03; cùng dataset/split, ledger `usage-7bf66f6aea83b7af`, kiểm tra registry Test và không chấm Test. Script ghi lỗi nếu cấu hình phân kỳ, chưa chạy.

- Đã khởi chạy `python -m scripts.tune_linear_rates_20261212` với OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, session 97327. Progress `reports/linear_tuning_rates_20261212/progress.json`; chưa có kết quả.

- Session 97327: learning rate 0,06 hoàn tất 12.000 bước, MAE Validation 157,901 triệu, chưa hội tụ; đang chạy learning rate 0,12. Không chấm Test.

### Kết quả thử tốc độ học Linear Regression — 2026-12-12

- Session 97327 hoàn tất `python -m scripts.tune_linear_rates_20261212`: dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, ledger `usage-7bf66f6aea83b7af`; Train 32.564 / Validation 4.496, tiền xử lý fit Train khớp snapshot, kiểm tra registry 6.194 group dành riêng, không chấm Test hồi cứu hay Test ứng viên; từng model lưu/tải lại khớp Validation.
- Log giá, ridge 0, 12.000 bước: learning rate 0,06 MAE Train/Validation 157,282/157,901 triệu, RMSE Validation 1.038,622 triệu, R² 0,4404; rate 0,12 MAE 154,888/155,399 triệu, RMSE 1.036,172 triệu, R² 0,4431. Hai cấu hình chưa hội tụ, không giá dự đoán không dương; rate 0,12 tốt nhất trên Validation đợt này, giảm MAE ~5,1% so rate 0,03 163,821 triệu. Nhóm dưới 500 triệu / 500 triệu đến dưới 1 tỷ / từ 1 tỷ MAE lần lượt 47,96 / 87,81 / 557,79 triệu trên 2.234 / 1.426 / 836 mẫu.
- Kết quả `reports/linear_tuning_rates_20261212/summary.json`, model/predictions/preprocessing cùng thư mục; script `scripts/tune_linear_rates_20261212.py`. Model log thử chưa tích hợp CLI và không thay default. Validation đã dùng nhiều lần, không suy ra hiệu năng độc lập; Test ứng viên chưa chấm. Script/report chưa commit/push.

### Đánh giá mô hình hiện tại — 2026-12-12 (đang làm)

- Người dùng yêu cầu đánh giá mô hình theo ngữ cảnh Linear Regression mới. Đang đối chiếu các model Linear log lr=0,12 và Decision Tree depth49 với run gốc trên cùng Validation; không dùng Test hồi cứu hoặc 22 Test ứng viên. Chưa có phân tích mới.

### Đánh giá các model hiện tại trên Validation — 2026-12-12

- Đã chạy `python -m scripts.evaluate_current_validation_20261212`: nạp các model đã lưu, tính lại dự đoán trên 4.496 Validation, so khớp ID/split/hash CSV, model depth49/preprocessing và dự đoán đã lưu, kiểm tra registry Test; không fit, không đọc/chấm Test. Báo cáo `reports/model_assessment_20261212/summary.json` và `by_price_band.csv`; script và report chưa commit/push.
- Trên Validation: Linear log lr0,12 MAE/RMSE 155,399/1.036,172 triệu, R² 0,4431, trung vị sai số tuyệt đối 47,77 triệu, 3.359/4.496 (74,71%) trong 20% giá rao; Decision Tree depth49 MAE/RMSE 107,794/798,478 triệu, R² 0,6693, trung vị sai số 36,67 triệu, 3.659/4.496 (81,38%) trong 20%. Tree49 tốt hơn Linear ~30,63% MAE trên tập này; cả hai đều là thử nghiệm, chưa thay model mặc định trong run `20261211T154918_44c9e632` là Decision Tree depth8 MAE 262,266 triệu. So sánh có thiên lệch chọn do dùng Validation nhiều lần.
- Linear log nhóm giá >=1 tỷ (836 mẫu) MAE 557,79 triệu, bias trung bình -375,02 triệu; nhóm dưới 500 triệu (2.234 mẫu) MAE 47,96 triệu, 500 triệu–dưới 1 tỷ (1.426 mẫu) 87,81 triệu. 462 mẫu kilomet thiếu: Linear MAE 242,27 triệu so với 145,45 triệu trên 4.034 mẫu km có giá trị; đây chỉ là tương quan theo nhóm, chưa chứng minh nguyên nhân. Kết quả Test ứng viên 22 tin chưa dùng; cần Test mới/đánh giá độc lập và làm rõ giá trị giá rao.


### Bỏ Random Forest khỏi dự án — 2026-12-12 (đang làm)

- Người dùng yêu cầu bỏ Random Forest. Đang loại thuật toán khỏi huấn luyện, lựa chọn CV/CLI, serialization và mã notebook hiện hành; giữ nguyên dataset, model và báo cáo thực nghiệm lịch sử. Các run cũ chọn Random Forest sẽ không còn dự đoán theo model đó. Chưa hoàn thành; chưa chạy kiểm thử.

- Đã loại Random Forest khỏi train/CV/CLI và serialization; xóa `car_price_ml/models/forest.py`, cập nhật lưới CV, tài liệu, bộ kiểm thử có sẵn và exporter notebook. Run cũ chọn Random Forest sẽ cần chỉ định model còn hỗ trợ; artifact lịch sử không sửa. Đang chuẩn bị tạo lại notebook; chưa chạy kiểm thử theo yêu cầu của phiên làm việc.

- Đã rà tĩnh các module Python và JSON cấu hình CV; `git diff --check` với `core.whitespace=cr-at-eol` đạt, tìm không còn import/CLI/hyperparameter rừng trong mã hiện hành. Đã cập nhật bộ kiểm thử sẵn có để loại kỳ vọng forest nhưng chưa chạy test suite. Đang tạo lại notebook sau thay đổi cuối; chưa push hoặc sửa bản Colab trên Drive.

### Kết quả bỏ Random Forest — 2026-12-12

- Đã loại Random Forest khỏi train, danh sách model, cấu hình CV mặc định/JSON, CLI và serializer; xóa `car_price_ml/models/forest.py`. Các phương pháp hiện tại: global median, grouped median, Linear Regression và Decision Tree. Dự đoán hoặc đánh giá run cũ từng chọn forest sẽ báo model không còn hỗ trợ; có thể chỉ định model khác có sẵn trong run khi dự đoán. Bảo tồn artifacts và báo cáo lịch sử.

### Giải thích mã nguồn và luồng hoạt động — 2026-12-12

- Đã đọc mã crawler, chuẩn bị dữ liệu, chia tập, tiền xử lý, mô hình, đánh giá và dự đoán; tạo `docs/GIAI_THICH_MA_NGUON.md` để giải thích luồng, vai trò các file, công thức và vị trí artifact. Phân biệt cấu hình mặc định, kết quả thí nghiệm và Test hồi cứu.
- Đã đối chiếu tĩnh các file và đường dẫn chính; không chạy huấn luyện hoặc kiểm thử trong lượt giải thích. Tài liệu mô tả workspace local tại thời điểm viết, notebook Colab đã chia sẻ có thể là bản cũ.

### Bổ sung KNN và tách thư mục mô hình — 2026-12-12 (đang làm)

- Đang triển khai KNN hồi quy bằng NumPy, tích hợp train tùy chọn, CV/refit/predict/serialization; tách mã từng mô hình vào thư mục riêng và giữ import tương thích. Chưa hoàn thành, chưa chạy huấn luyện hoặc kiểm thử.

### Kết quả bổ sung KNN — 2026-12-12

- Đã thêm `models/knn/model.py`: KNN hồi quy NumPy, Euclid, trung bình k láng giềng, lưu/tải X và y, chia lô dự đoán để giới hạn ma trận khoảng cách tạm thời. Mặc định train không chạy KNN; dùng `--include-knn --knn-neighbors 5`. CV có thể chỉ định `examples/cv_knn.json`; refit/predict hỗ trợ model đã lưu. Điểm Train KNN có thể chứa chính mẫu đó trong láng giềng. KNN có thể chậm và bundle JSON lớn trên dataset hiện tại.

### Tách hồi quy tuyến tính và Ridge — 2026-12-12 (đang làm)

- Đang tách hai model độc lập trong train/CV/predict: tuyến tính không Ridge và Ridge có hệ số dương, giữ khả năng đọc artifact `linear_regression` lịch sử. Chưa hoàn thành hoặc kiểm thử.

### Kết quả tách hồi quy tuyến tính và Ridge — 2026-12-12

- Đã thêm `models/linear/ordinary/model.py` và `models/linear/ridge/model.py`, dùng chung loss/gradient và Batch GD trong `models/linear/model.py`. Train mới fit riêng `linear_regression` (ridge=0) và `ridge_regression` (ridge dương mặc định 0,01), mỗi model có metric/hội tụ riêng; CLI `--ridge` chỉ đặt hệ số cho model Ridge và phải dương. Đã tích hợp serializer, dự đoán và ứng viên CV mặc định.

### Huấn luyện KNN — 2026-12-12 (đang làm)

- Đang chuẩn bị train KNN k=5 trên Train của run `20261211T154918_44c9e632` (32.564 Train, 4.496 Validation), sử dụng ledger và kiểm tra registry nhóm Test. Dự kiến lưu bundle KNN có thể dùng với lệnh dự đoán; chưa fit, chưa có metric.

- Đã chạy `python -m scripts.train_knn_20261212`: run `20261212T160922_73519366`, k=5, Train 32.564, Validation 4.496; MAE 122,350 triệu VND, RMSE 713,644 triệu, R² 0,73583; bundle 49.732.180 byte. Không chấm Test; chưa kiểm tra dự đoán qua CLI.

### Kết quả huấn luyện KNN — 2026-12-12

- Model: `saved_models/20261212T160922_73519366/bundle.json`; báo cáo, split và dự đoán Validation: `experiments/20261212T160922_73519366/`. Dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`; preprocessing được fit lại trên Train và khớp run nguồn. Dự đoán: `python -m car_price_ml predict --run-id 20261212T160922_73519366 --model knn --input examples/predict_car.json`.

### Đánh giá KNN — 2026-12-12 (đang làm)

- Người dùng yêu cầu đánh giá KNN `20261212T160922_73519366`. Đang tải model để đánh giá lại Validation và phân tích theo khoảng giá, kilomet; chưa chấm Test được bảo vệ.

### Kết quả đánh giá KNN — 2026-12-12

- Đã chạy `python -m car_price_ml evaluate --run-id 20261212T160922_73519366 --partition validation`; model đã lưu tải lại thành công, metric trùng kết quả lúc train. Kết quả `experiments/20261212T160922_73519366/evaluations/validation_20261212T161426455593.json`. Chưa chấm Test hồi cứu hoặc tập ứng viên.

### So sánh số láng giềng KNN — 2026-12-12 (đang làm)

- Người dùng yêu cầu thử k=1,3,5,7,10,15,20 trên cùng Train/Validation. Đang dựng lại ledger vì đã có run KNN mới; chưa có kết quả thử k. Tập Test và tập ứng viên tiếp tục được bảo vệ.
- Đã dựng thành công ledger `usage-62b28cf0ba2cd1da`, bao gồm run KNN trước; chuẩn bị chạy `python -m scripts.compare_knn_k_20261212 --usage-id usage-62b28cf0ba2cd1da`.

### Kết quả so sánh k KNN — 2026-12-12

- Đã chạy `python -m scripts.compare_knn_k_20261212 --usage-id usage-62b28cf0ba2cd1da`: 32.564 Train, 4.496 Validation, preflight ledger/registry, preprocessing chỉ fit Train, k=5 tái hiện run cũ, không chấm Test. Bảng/nhãn/dự đoán từng k tại `reports/knn_k_comparison_20261212/summary.json` và `validation_predictions.csv`.

### Thử k=2,4,6,8,9 — 2026-12-12 (đang làm)

- Dùng split và preprocessing của đợt trước, ledger `usage-620cced8bc027250`; `k=5` được chạy lại làm mốc đối chiếu. Chưa có kết quả mới, không chấm Test.

### Kết quả thử k=2,4,6,8,9 — 2026-12-12

- Đã chạy `python -m scripts.compare_knn_more_k_20261212 --usage-id usage-620cced8bc027250` trên 32.564 Train/4.496 Validation; preflight ledger, nhóm Test, preprocessing fit Train và k=5 khớp run trước. Kết quả `reports/knn_more_k_comparison_20261212/summary.json`; không chấm Test.
- MAE (triệu VND): k=2 118,369; k=4 121,669; k=6 124,009; k=8 130,025; k=9 132,760. K=2 tốt nhất trong các k=1..10,15,20 đã thử trên Validation này; k=3 trước đó 120,613. Đã lưu model k=2 run `20261212T164416_e6562931` và đánh giá lại Validation qua CLI, MAE khớp. Validation đã dùng nhiều lần, chưa có kết luận trên Test độc lập.
- Đã dựng ledger mới `usage-9813f944f5966b23` (55.211 nhóm, 10 thí nghiệm) sau khi lưu model k=2; dùng ledger này cho tiền kiểm train/CV kế tiếp.

### Thử k lớn — 2026-12-13 (đang làm)

- Đang so sánh k=25,30,40,50,75,100 trên cùng Train/Validation với k=2 và k=5 làm mốc, ledger `usage-9813f944f5966b23`; không chấm Test. Chưa có kết quả.

### Kết quả thử k lớn — 2026-12-13

- Đã chạy `python -m scripts.compare_knn_large_k_20261213 --usage-id usage-9813f944f5966b23` trên 32.564 Train, 4.496 Validation; preprocessing fit Train khớp nguồn, tiền kiểm ledger/nhóm Test, dự đoán k=2 và k=5 khớp các run tham chiếu; chưa chấm Test. Kết quả `reports/knn_large_k_comparison_20261213/summary.json` và `validation_predictions.csv`.
- MAE Validation triệu VND: k=25 170,289; k=30 177,379; k=40 189,819; k=50 198,860; k=75 215,657; k=100 228,795. Tất cả cao hơn k=2 118,369; k=2 vẫn tốt nhất theo MAE trong các k đã thử, chỉ trên Validation đã dùng nhiều lần.
- Lượt này chỉ lưu báo cáo và dự đoán, không tạo experiment/model mới; ledger `usage-9813f944f5966b23` không bị đổi bởi lượt này. Model k=2 vẫn ở `saved_models/20261212T164416_e6562931/`.

### Quét k từ 1 đến 100, bước 1 — 2026-12-13 (đang làm)

- Đang quét từng giá trị nguyên k=1..100 trên cùng Train/Validation và ledger `usage-9813f944f5966b23`. Đối chiếu các k đã chạy trước, không chấm Test; chưa có kết quả mới.

### Kết quả quét k từ 1 đến 100 — 2026-12-13

- Đã chạy `python -m scripts.compare_knn_step1_20261213 --usage-id usage-9813f944f5966b23`; dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, 32.564 Train/4.496 Validation, preprocessing fit Train, preflight nhóm Test. Quét đủ 100 giá trị nguyên, MAE 18 cấu hình đã chạy khớp báo cáo trước, k=2 và k=5 khớp dự đoán đã lưu. Không chấm Test.
- K=2 MAE 118,369 triệu thấp nhất trong khoảng k=1..100; k=3 120,613, k=4 121,669, k=1 121,697, k=5 122,350. Theo RMSE k=1 thấp nhất 653,633 triệu. K=2 cũng có MAE thấp nhất trong khoảng k=1..100 ở cả ba nhóm giá được phân tích: <500 triệu 50,88; 500 triệu–<1 tỷ 77,49; >=1 tỷ 368,43 triệu. Các kết quả chỉ dựa trên Validation đã dùng nhiều lần, không chứng minh tốt nhất cho dữ liệu khác hoặc k>100.
- Báo cáo đầy đủ `reports/knn_step1_comparison_20261213/summary.json`, dự đoán 100 cột `validation_predictions.csv`; không tạo run mới, ledger `usage-9813f944f5966b23` tiếp tục dùng được nếu registry không thay đổi. Model k=2 đã có `20261212T164416_e6562931`.

### Chạy hai mô hình tuyến tính — 2026-12-13 (đang làm)

- Chuẩn bị train hai model mới `linear_regression` không Ridge và `ridge_regression` với lambda=0,01, cùng 32.564 Train/4.496 Validation và ledger `usage-9813f944f5966b23`. Dùng giá gốc quy về triệu VND, learning rate 0,03 và tối đa 10.000 vòng. Không chấm Test. Chưa có kết quả mới.
- Phiên đang chạy `scripts.train_linear_models_20261213`: model không Ridge đã hoàn tất 10.000 vòng, MAE Validation 276,067 triệu, `converged=False`; đã lưu model tạm và kết quả trong `reports/linear_models_20261213/`. Ridge 0,01 đang fit. Chưa có bundle chung hoặc đánh giá Test.

### Kết quả chạy hai mô hình tuyến tính — 2026-12-13

- Đã chạy `python -m scripts.train_linear_models_20261213 --usage-id usage-9813f944f5966b23`: dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, 32.564 Train/4.496 Validation, 359 đặc trưng, giá gốc triệu VND, learning rate 0,03, 10.000 vòng. Ledger/registry, Test và preprocessing fit Train đã tiền kiểm; không chấm Test.
- Không Ridge: MAE Validation 276,067 triệu, RMSE 1.062,460 triệu, R² 0,41446, 299 dự đoán không dương; Ridge lambda 0,01: MAE 330,362 triệu, RMSE 1.091,567 triệu, R² 0,38194, 307 dự đoán không dương. Cả hai hết 10.000 vòng, chưa hội tụ; lựa chọn Validation trong run là không Ridge. Chưa kết luận điều chuẩn Ridge nói chung kém hơn; cần thử tham số và Test độc lập.
- Bundle `saved_models/20261212T173105_83d4d31d/bundle.json`, manifest/split/Validation predictions `experiments/20261212T173105_83d4d31d/`; model riêng, cấu hình, giá và thống kê `reports/linear_models_20261213/`. Đã dựng ledger `usage-82b6109e6201314e` (55.211 nhóm, 11 thí nghiệm) sau run; chưa kiểm thử dự đoán qua CLI.

### Tiếp tục tuyến tính đến hội tụ — 2026-12-13 (đang làm)

- Đang tiếp tục hai model từ run `20261212T173105_83d4d31d`, giữ objective, learning rate và ngưỡng gradient 1e-6; tăng tốc các bước Batch GD tương đương bằng biểu diễn phổ của hàm bậc hai, kiểm tra gradient trực tiếp trên toàn Train. Số bước tăng tốc là số bước tương đương, không chạy từng bước. Dùng ledger `usage-82b6109e6201314e`; chưa có kết quả hội tụ, không chấm Test.
- Đã chạy `scripts.converge_linear_models_20261213`, cả hai đạt ngưỡng gradient thực: không Ridge 2,353e-10 sau thêm 4.194.304 bước tương đương; Ridge 0,01 6,055e-7 sau thêm 65.536 bước tương đương. MAE Validation lần lượt 263,537 và 330,342 triệu, 305/307 dự đoán không dương. Run mới `20261212T174134_c86d44bc`; đang đối chiếu load/evaluate và cập nhật ledger. Không chấm Test.

### Kết quả tuyến tính hội tụ — 2026-12-13

- Đã chạy `python -m scripts.converge_linear_models_20261213 --usage-id usage-82b6109e6201314e` trên Train 32.564/Validation 4.496, objective và preprocessing cũ; tiền kiểm ledger/nhóm Test. Không Ridge: gradient chuẩn trực tiếp 2,353e-10 <= 1e-6, MAE Validation 263,537 triệu, RMSE 1.055,968 triệu, R² 0,4216, 305 dự đoán không dương; Ridge lambda 0,01: chuẩn 6,055e-7, MAE 330,342 triệu, RMSE 1.091,549 triệu, R² 0,3820, 307 không dương.
- Tiếp tục dùng tăng tốc phổ cho objective bậc hai, chỉ giữ 327/360 chiều phổ có trị riêng trên ngưỡng số ở model không Ridge và 360/360 ở Ridge; số cập nhật thêm 4.194.304/65.536 là tương đương trong biểu diễn phổ, không phải thực thi từng vòng. Mốc cuối được xác nhận bằng gradient trực tiếp trên toàn Train; `loss_history` sau 10.000 vòng gốc chỉ ghi các mốc, không phải từng bước.
- Model/bundle `saved_models/20261212T174134_c86d44bc/bundle.json`; kết quả và gradient từng mốc `reports/linear_convergence_20261213/summary.json`; lệnh `evaluate --run-id 20261212T174134_c86d44bc --partition validation` đã tải lại và khớp metric. Không chấm Test; Validation đã dùng nhiều lần. Đã dựng ledger `usage-7ce4eaa468a8b9bc` (55.211 nhóm, 12 thí nghiệm).
- MAE Validation triệu VND: k=1 121,697; k=3 120,613; k=5 122,350; k=7 126,257; k=10 136,567; k=15 151,612; k=20 162,417. K=3 tốt nhất theo MAE trên Validation đã dùng nhiều lần, giảm khoảng 1,42% so với k=5; k=1 RMSE 653,633 triệu thấp hơn k=3 739,702 triệu. Không suy ra hiệu quả độc lập.
- Đã lưu model được chọn k=3 vào run `20261212T163758_d79bb5c6`; `python -m car_price_ml evaluate --run-id 20261212T163758_d79bb5c6 --partition validation` tải thành công và tái hiện MAE. Sau khi lưu run đã dựng lại ledger `usage-620cced8bc027250` (55.211 nhóm, 9 thí nghiệm); dùng ledger mới cho tiền kiểm train/CV kế tiếp. Chưa chấm Test.
- `python -m scripts.report_knn_validation_20261212` xuất `reports/knn_assessment_20261212/summary.json`, đối chiếu hash tập Validation, split và ID/nhãn, bảo vệ nhóm dự trữ, so sánh dự đoán lưu với metric; không fit hoặc chấm Test. Trên 4.496 Validation: MAE 122,350 triệu, RMSE 713,644 triệu, R² 0,73583; median sai số 41,8 triệu, 3.497 mẫu (77,78%) trong 20% giá rao. Nhóm <500 triệu (2.234 mẫu) MAE 51,70 triệu; 500 triệu–<1 tỷ (1.426) 78,50 triệu; >=1 tỷ (836) 385,96 triệu, bias -148,85 triệu. Nhóm km thiếu (462) MAE 195,49 triệu so với km có giá trị (4.034) 113,97 triệu; đây là tương quan, chưa chứng minh nguyên nhân.
- Cùng Validation, MAE grouped median 263,32 triệu; Linear log thử nghiệm 155,40; Tree depth49 thử nghiệm 107,79. KNN RMSE 713,64 triệu thấp hơn Tree49 798,48 dù MAE cao hơn. Validation được dùng nhiều lần, Tree49 đã chọn trên chính tập này; không suy ra hiệu năng độc lập. Ledger cũ đã stale sau khi thêm run; cần `build-usage` trước train/CV sau.
- Đã chạy tiền kiểm ledger `usage-7bf66f6aea83b7af`, không có nhóm Test được bảo vệ trong Train/Validation; không chấm 2.371 Test hồi cứu hay tập ứng viên. Validation được dùng nhiều lần, không phải đánh giá độc lập. Đã thử `python -m car_price_ml build-usage` sau khi thêm run; tiến trình lâu và không in kết quả, đã chủ động dừng, chưa có ledger mới. Các ledger trước đó không còn cập nhật theo registry run mới: cần chạy lại `build-usage` và đợi hoàn tất trước khi train/CV tiếp theo. Không chạy bộ test hoặc kiểm tra dự đoán model vừa lưu trong lượt này.
- Artifact/CV cũ vẫn dùng tên `linear_regression` với ridge bất kỳ; tiếp tục đọc theo tham số đã lưu, không thay đổi model cũ. Dự đoán tuyến tính trả hệ số `ridge` thực tế. Model Ridge tên mới chỉ có trong run mới. Cần theo quy tắc ledger và dataset development trước khi train; chưa chấm Test.
- Phân tích cú pháp tĩnh 37 file Python và 2 JSON; `git diff --check` đạt, chỉ cảnh báo LF/CRLF. Không chạy test suite, train hoặc dự đoán; chưa có kết quả so sánh hai model mới. Cần kiểm thử train/CV/save-load khi được yêu cầu. Xuất lại notebook local sau cập nhật này; notebook Drive không tự đồng bộ.
- Đã chuyển baseline/linear/tree vào các thư mục riêng, giữ đường import cũ bằng `__init__.py`; phần đánh giá bundle chỉ duyệt model đang hỗ trợ và có sẵn trong run để không yêu cầu KNN ở artifact cũ. Đã cập nhật tài liệu và exporter notebook. Không thay đổi tập dữ liệu hay các model đã lưu; chưa train KNN và chưa có metric KNN.
- Đã phân tích cú pháp tĩnh 34 file Python và 3 file JSON/notebook; `git diff --check` đạt, chỉ có cảnh báo chuyển LF/CRLF. Không chạy test suite, dự đoán, huấn luyện hoặc đánh giá trong lượt này. Cần kiểm thử KNN và luồng train/CV/save-load khi người dùng yêu cầu kiểm thử; cần cập nhật notebook trên Drive thủ công sau khi xuất bản local.
- Đã cập nhật tài liệu hiện hành, điều chỉnh bộ test có sẵn và tạo lại `notebooks/Car_Crawler_Visual.ipynb`, `notebooks/Car_Crawler_Team.ipynb` với run tree `refit_20261112T014726_ec981a7e`. Đã phân tích cú pháp 12 file Python/JSON, kiểm tra tĩnh không còn import/CLI/hyperparameter forest và `git diff --check` (CRLF cho phép) đạt; chưa chạy test suite, huấn luyện, dự đoán hoặc đánh giá. Notebook JSON được xuất thành công, notebook trực quan không còn source `forest.py`; chưa chạy Colab. Bản Colab trên Drive vẫn là snapshot cũ; cần người dùng cập nhật thủ công nếu muốn chia sẻ phiên bản mới. Chưa commit/push. Test dành riêng chưa sử dụng.


## Cập nhật Git 13/12/2026

- Đã đẩy commit `d43ba96` lên nhánh `ml-models-update-20261213`; dữ liệu, model và báo cáo vẫn ở máy.
- Không chạy thêm kiểm thử trong lượt đẩy mã nguồn. Test dự phòng chưa được đánh giá.

## Phát triển cây quyết định và rừng ngẫu nhiên — 13/12/2026

- Khôi phục Random Forest NumPy tại `car_price_ml/models/forest/`, nối train tùy chọn `--include-forest`, CV, refit, serializer và predict; hỗ trợ schema forest lịch sử về mặt mã nguồn. Dự đoán cộng dồn từng cây để tránh giữ ma trận dự đoán toàn bộ rừng.
- Thêm ngưỡng dừng trước khi chia `min_impurity_decrease` cho cây và rừng: `(SSE nút cha - SSE hai nút con) / số mẫu nút`, mặc định 0, với giá huấn luyện tính bằng triệu VND. Thêm CLI điều chỉnh min_samples_split, max_features và ngưỡng này; ví dụ CV `examples/cv_trees.json`. Mặc định train vẫn không tự chạy forest.
- Dataset mới nhất `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, Train 32.564 và Validation 4.496; ledger gần nhất `usage-7ce4eaa468a8b9bc` cần xác nhận còn hiệu lực trước lần fit. Test hồi cứu và Test ứng viên chưa được dùng trong lượt này.
- Chưa huấn luyện forest/cây bằng mã mới, chưa chạy kiểm thử, chưa xác nhận load model lịch sử hay độ chính xác dự đoán; không đưa ra kết quả mới. Validation đã sử dụng nhiều lần, cần Test độc lập sau khi chốt cấu hình. Bước tiếp theo: khi được yêu cầu kiểm tra, chạy kiểm thử cây/rừng/save-load và thí nghiệm có preflight bảo vệ nhóm Test; tập này bị train CLI chặn vì chứa Test, không tự bỏ qua guard.
- Đã phân tích cú pháp tĩnh 9 file Python và JSON cấu hình, `git diff --check` với `cr-at-eol` đạt. Đã xuất lại hai notebook local từ model refit cũ `refit_20261112T014726_ec981a7e`; notebook chứa mã mới nhưng chưa chạy trên Colab, bản Drive không tự cập nhật và không kèm dataset huấn luyện mới.

## Tối ưu mô hình — 13/12/2026 (đang làm)

- Người dùng yêu cầu tối ưu các mô hình trong bối cảnh cây quyết định và rừng ngẫu nhiên. Chuẩn bị so sánh cây depth 49/leaf 5 với mốc depth 49/leaf 2 và forest bootstrap/đặc trưng ngẫu nhiên trên cùng Train/Validation. Các kết quả KNN và tuyến tính trước được giữ làm tham khảo; Validation đã dùng nhiều lần.
- Tiền kiểm dataset/split/ledger/nhóm Test và preprocessing fit Train trước khi chạy; không chấm Test. Chưa có kết quả thí nghiệm mới.
- Đã chạy `python -m scripts.optimize_trees_20261213 --usage-id usage-7ce4eaa468a8b9bc`, session 18557. Preflight thành công: 32.564 Train, 4.496 Validation; đang fit cây depth 49/leaf 5, sau đó forest 3/5/10/20 cây depth 32/leaf 2/sqrt. Tiến độ `reports/tree_forest_optimization_20261213/progress.json`. Chưa có metric mới.
- Session 18557 hoàn tất, không chấm Test. MAE Validation (triệu VND): cây depth49/leaf5 109,155; cây tham chiếu depth49/leaf2 107,794; forest depth32/leaf2/sqrt với 3/5/10/20 cây lần lượt 207,275/197,917/199,437/202,533. Dự đoán, model và kết quả ở `reports/tree_forest_optimization_20261213/`; forest 5 cây tốt nhất trong các mốc này. Validation đã được dùng nhiều lần. Chuẩn bị thử số đặc trưng lớn hơn cho rừng trên cùng split.
- Người dùng yêu cầu tiếp tục thử tham số đến hội tụ và báo kết quả. Với hồi quy dùng chuẩn gradient thực; KNN/cây/rừng không có cùng định nghĩa hội tụ, báo phạm vi tham số, xu hướng và điều kiện dừng thực tế thay vì khẳng định tối ưu toàn cục. Không dùng Test dự phòng.
- Đã chạy `scripts.tune_log_linear_convergence_20261213 --usage-id usage-7ce4eaa468a8b9bc`: 5 cấu hình log giá, ridge 0/0,00001/0,0001/0,001/0,01 đều đạt chuẩn gradient trực tiếp <=1e-6 trên Train bằng tăng tốc phổ bước GD tương đương, không thực thi từng vòng. MAE Validation triệu VND lần lượt 154,283/154,354/155,586/170,581/225,365. Model thử log chưa nối CLI; lưu `reports/log_linear_converged_20261213/`, chưa chấm Test.
- Đang chạy `scripts.tune_forest_features_20261213 --usage-id usage-7ce4eaa468a8b9bc --fraction 0.25 --trees 10`, session 17397; báo cáo từng cây trong `reports/forest_features_25_10_20261213/progress.json`. Chưa có kết luận cuối; không chấm Test.
- Đã khởi chạy cấu hình đối chiếu `--fraction 0.5 --trees 10`, session 64496; preflight thành công, tiến độ ở `reports/forest_features_50_10_20261213/progress.json`. Hai cấu hình rừng cùng seed/depth 32/leaf 2, tập Test không được chấm.
- Đang chạy `scripts.tune_knn_weighted_20261213 --usage-id usage-7ce4eaa468a8b9bc`, session 40111: tiền kiểm đã thành công; thử k=1..20 với trọng số 1/d và 1/d², dự đoán cùng khoảng cách được xử lý riêng. KNN có trọng số mới chỉ là thí nghiệm, chưa nối CLI. Kết quả và tiến độ `reports/knn_weighted_20261213/`; chưa có kết quả cuối, không chấm Test.
- Session 40111 hoàn tất: KNN 1/d, k=5 đạt MAE Validation 110,120 triệu; 1/d k=6 là 110,121 triệu; KNN đều k=2 trước đó 118,369 triệu. Phạm vi thử trọng số k=1..20; không chứng minh tốt nhất toàn cục. Đã thêm `weights` vào KNN và `--knn-weights` vào train; session 79040 đang tạo run có thể predict, đối chiếu với kết quả thí nghiệm. Chưa có run hoặc ledger mới cho đến khi session hoàn thành.
- Forest 25% đặc trưng hoàn tất 10 cây, MAE Validation tốt nhất tại 10 cây 111,779 triệu; forest 50% vẫn đang chạy session 64496. Chưa chấm Test, chưa kết luận hội tụ số cây.
- Session 79040 đã lưu KNN trọng số 1/d k=5 tại run `20261212T182027_70d68c46`, MAE/RMSE Validation 110,120/706,055 triệu, R² 0,741414; đối chiếu dự đoán từ lớp KNN với thí nghiệm thành công. Đang đánh giá lại Validation từ bundle ở session 90260. Registry thay đổi nên ledger `usage-7ce4eaa468a8b9bc` đã cũ; session 64879 đang dựng ledger mới.
- Session 90260 đã nạp lại run KNN và đánh giá Validation, MAE khớp 110,119520576 triệu; session 64879 dựng ledger mới `usage-3f95cc867d98b760`. Không chấm Test.
- Đang thử cây depth49/leaf1/gain0 ở session 69361 và depth49/leaf2/gain25 ở session 71501 bằng `scripts.tune_tree_stopping_20261213 --usage-id usage-3f95cc867d98b760`; preflight cả hai thành công. Các model/lượt này chưa có metric.
- Forest 50% đặc trưng đang chạy: MAE Validation 6 cây 105,794 triệu và 7 cây 106,008 triệu; chưa chạy xong 10 cây và không suy ra đã hội tụ. Kết quả tạm tại `reports/forest_features_50_10_20261213/progress.json`.
- Forest 50% đã hoàn tất 10 cây, MAE Validation 103,298 triệu; cấu hình này đang tiếp tục từ chính 10 cây đã lưu bằng `scripts.continue_forest_20261213 --usage-id usage-3f95cc867d98b760`, session 71583. Quy tắc dừng thực nghiệm: thay đổi tuyệt đối MAE Validation dưới 0,5% trong 3 lần thêm cây liên tiếp, tối đa 25 cây; đây là quy tắc ổn định thực nghiệm, không chứng minh hội tụ toán học hoặc tổng quát hóa. Tập Test chưa chấm.
- Cây depth49/leaf2/gain25 đã hoàn thành: MAE Validation 107,723 triệu; cây leaf1/gain0 đang chạy session 69361.
- Cây leaf1/gain0 hoàn tất MAE 109,709 triệu; forest tiếp tục tới 11 cây MAE 102,707 triệu, chưa đạt quy tắc ổn định 3 lần. Chưa chấm Test.
- Forest tiếp tục tới 12 cây MAE 101,545 triệu, chưa đạt quy tắc ổn định; tiến độ thực tế trong `reports/forest_features_50_continued_20261213/progress.json`. Điểm khôi phục model đang lưu là 10 cây ở `reports/forest_features_50_10_20261213/` nếu phiên bị ngắt.
- Dự đoán CLI KNN run `20261212T182027_70d68c46` với `examples/predict_car.json` thành công, Fortuner 2018 trả 660.992.390 VND; đây chỉ là ví dụ giá rao. Đã xuất lại hai notebook local chứa mã KNN mới, vẫn nhúng model Tree refit cũ và chưa cập nhật bản Colab Drive.
- Forest tiếp tục tới 14 cây: MAE Validation ở 12/13/14 cây lần lượt 101,545/101,748/102,620 triệu; chưa đạt quy tắc ổn định. Model đầy đủ đã lưu gần nhất vẫn là 10 cây, session 71583 tiếp tục tính.
- Forest tiếp tục tới 15 cây MAE Validation 101,401 triệu, vẫn chưa đạt quy tắc ổn định; không khẳng định rừng luôn tốt hơn khi thêm cây. Nếu dừng đột ngột, từ cây 11 trở đi chưa có model lưu, cần dựng lại từ model 10 cây và theo dõi registry/ledger.
- Forest tiếp tục tới 16 cây MAE Validation 100,607 triệu, chưa đạt quy tắc ổn định; session 71583 vẫn chạy, tối đa 25 cây.
- Forest tiếp tục tới 17 cây MAE Validation 99,682 triệu; session 71583 vẫn chạy, chưa đạt quy tắc ổn định.
- Forest tiếp tục tới 18 cây MAE Validation 98,931 triệu; session 71583 vẫn chạy. Mốc model lưu cuối cùng vẫn là 10 cây nếu phải khôi phục sau gián đoạn.
- Forest tới 20 cây: MAE 19 cây 98,794 triệu, 20 cây 99,170 triệu. Chưa đạt 3 lần thay đổi liên tiếp dưới 0,5%; session 71583 tiếp tục. Validation đã được sử dụng nhiều lần, không phải Test độc lập.
- Session 71583 hoàn tất 21 cây: MAE Validation 98,708 triệu; đạt quy tắc ổn định MAE tương đối <0,5% trong 3 lần thêm cây liên tiếp, không phải hội tụ toán học hay bảo đảm tổng quát hóa. Chọn 21 cây theo MAE Validation trong các mốc 1..21; model `reports/forest_features_50_continued_20261213/forest_best.json`. Không chấm Test. Session 19768 đang chuyển model sang run CLI và đối chiếu dự đoán.
- Session 19768 đã lưu forest run `20261212T183349_c9005e15`; nạp lại đánh giá Validation khớp MAE 98,708 triệu, RMSE 705,429 triệu, R² 0,741873. Dự đoán CLI cho Fortuner trong `examples/predict_car.json` trả 625.856.349 VND. Không chấm Test. Đang dựng ledger mới tại session 82815 sau khi tạo run.
- Phiên ledger 82815 không hoàn tất sau nhiều phút, đã ngắt và chạy lại `python -c "from car_price_ml.usage import build_usage; print(build_usage()['id'], flush=True)"` ở session 26387 để chỉ in ID. Chưa có ledger mới; cần chờ trước khi tạo run cây đơn hoặc fit tiếp.
- Session 26387 dựng ledger `usage-04996f6fc18f7742`; đã lưu cây depth49/leaf2/gain25 vào run `20261212T184043_0a2edaa4`, nạp lại đánh giá Validation và dự đoán mẫu thành công (690.000.000 VND). Sau khi tạo run, ledger này đã cũ; session 4228 đang dựng ledger mới bằng lệnh Python chỉ in ID. Báo cáo tổng hợp `reports/optimization_20261213.md`.
- Session 4228 hoàn tất ledger mới `usage-48747958e9235950`. Các run Forest, KNN và Decision Tree mới đã nạp lại và tái hiện MAE Validation. Chưa đánh giá Test dự phòng hoặc Test hồi cứu; không chạy test suite. Các kết quả trên Validation có thiên lệch lựa chọn do đã thử nhiều cấu hình. Bước tiếp theo là bảo vệ và chuẩn bị một tập Test độc lập đủ lớn, sau đó chỉ đánh giá cấu hình đã chốt; không xem 22 ứng viên thiếu số chỗ là tập Test đủ đại diện.
- Các thay đổi mã, notebook, script và báo cáo trong lượt này chưa commit/push. Model và dataset vẫn nằm tại máy local, được `.gitignore` loại khỏi Git.

## Thử cấu hình khác cho cây và rừng — 13/12/2026 (đang làm)

- Người dùng yêu cầu thử các cấu hình khác. Chuẩn bị so sánh Decision Tree depth49/leaf3 và depth60/leaf2/gain25; Random Forest depth32/leaf2/75% đặc trưng và depth49/leaf2/50% đặc trưng, mỗi rừng tối đa 6 cây để so sánh cùng số cây với lượt trước.
- Sử dụng dataset `used-cars-v1-d35c47b5b4f3a7ac`, split `group-3a65f6f44dbb8282`, ledger gần nhất `usage-48747958e9235950`; cần tiền kiểm đầy đủ trước fit, chỉ dùng 32.564 Train/4.496 Validation, không chấm Test. Chưa có kết quả mới. Validation đã được sử dụng nhiều lần, kết quả có thiên lệch chọn.
- Đã khởi chạy `scripts.compare_tree_forest_configs_20261213 --usage-id usage-48747958e9235950 --config <tên>` cho bốn cấu hình: `tree_d49_leaf3` session 54922, `tree_d60_leaf2_gain25` session 72103, `forest_d32_f75_leaf2` session 86790 và `forest_d49_f50_leaf2` session 1164. Tiến độ `reports/tree_forest_configs_20261213/<tên>/progress.json`; rừng checkpoint sau mỗi 3 cây và có tùy chọn `--resume` nếu bị ngắt. Chưa có kết quả mới.
- Cả bốn session đã tiền kiểm thành công fingerprint dataset, nhóm Test được bảo vệ và preprocessing chỉ fit Train; bắt đầu huấn luyện. Chưa có kết quả Validation mới.
- Cây depth49/leaf3 hoàn tất MAE Validation 113,543 triệu, cao hơn mốc depth49/leaf2/gain25 107,723 triệu. Hai rừng mới đến 1 cây: depth32/75% 125,492 triệu, depth49/50% 140,851 triệu; các số rừng là kết quả tạm. Cây depth60 đang chạy. Không chấm Test.
- Cây depth60/leaf2/gain25 hoàn tất MAE Validation 107,818 triệu, so với depth49/leaf2/gain25 107,723 triệu. Rừng depth49/50% đến 3 cây MAE 110,637 triệu; rừng depth32/75% đến 2 cây 113,675 triệu. Hai rừng còn chạy, chưa kết luận từ các mốc tạm.
- Forest depth49/50% đã đến 5 cây, MAE Validation 106,574 triệu; forest depth32/75% đến 4 cây, MAE 108,641 triệu. Cả hai đã lưu checkpoint 3 cây, chưa hoàn tất 6 cây. Mốc forest cũ depth32/50% tại 5 cây là 109,480 triệu.
- Forest depth49/50%/leaf2 đã hoàn tất 6 cây: MAE Validation 103,543 triệu; forest depth32/75% còn chạy (5 cây: 108,210 triệu). Forest cũ depth32/50% tại 6 cây là 105,794 triệu. Không chấm Test và chưa đổi model đã chọn.
- Cả bốn cấu hình hoàn tất. Tree depth49/leaf3: MAE/RMSE 113,543/694,670 triệu, R² 0,7497; tree depth60/leaf2/gain25: 107,818/798,534, R² 0,6692. Forest 6 cây depth32/75%: 106,165/716,743, R² 0,7335; depth49/50%: 103,543/736,373, R² 0,7187. Mốc cũ 6 cây depth32/50%: 105,794/725,350, R² 0,7271. Model cũ 21 cây MAE 98,708 vẫn tốt nhất theo MAE trong các lượt đã chạy; không so sánh công bằng tác động cấu hình ở số cây khác nhau. Chi tiết `reports/tree_forest_configs_20261213/REPORT.md` và `summary.json` từng cấu hình; các model mới chỉ lưu payload thực nghiệm, chưa tạo run CLI.
- Đã tính lại dự đoán Validation từ model còn trong bộ nhớ để đối chiếu MAE, lưu `model.json` và checkpoint rừng 3 và 6 cây; chưa kiểm tra tải lại `model.json`. Không chấm Test hoặc thay đổi dataset/model run cũ; không chạy test suite. Không có experiment registry mới, ledger `usage-48747958e9235950` không thay đổi bởi lượt chạy chỉ ghi báo cáo này. Các thay đổi chưa commit/push; lần sau cân nhắc thử số cây bằng nhau cho các rừng hứa hẹn và đánh giá model đã chốt trên Test độc lập đủ lớn.

## Mở rộng thử cây và rừng — 13/12/2026 (đang làm)

- Người dùng yêu cầu thử nhiều hơn. Chuẩn bị tiếp tục hai rừng đã lưu 6 cây lên 21 cây: depth32/75% và depth49/50%, cùng seed 42/leaf2 để so với rừng cũ depth32/50%/21 cây. Dự kiến lưu checkpoint sau mỗi 3 cây để khôi phục khi bị ngắt.
- Thử thêm cây depth49/leaf2/gain100, depth49/leaf3/gain25 và depth32/leaf2/gain25; dùng dataset/split/ledger `usage-48747958e9235950` như lượt trước. Chưa fit hay có kết quả mới; Validation đã dùng nhiều lần, không chấm Test.
- Đã chạy tiếp hai rừng từ checkpoint 6 cây bằng `scripts.extend_forest_21_20261213 --usage-id usage-48747958e9235950`: depth32/75% session 47181 và depth49/50% session 82441; tiền kiểm và tái tạo điểm checkpoint thành công. Tiến độ `reports/forest_21_compare_20261213/<cấu hình>/progress.json`; checkpoint mỗi 3 cây, có `--resume`. Hai phiên đang hướng đến 21 cây.
- Người dùng nói giới hạn là 100, đang chờ làm rõ giới hạn áp dụng cho số cây, độ sâu hay số cấu hình. Tiếp tục hai rừng tới 21 và thử cây theo kế hoạch trong khi chờ; chưa quyết định phạm vi quét phụ thuộc câu trả lời.
- Ba lượt cây đã khởi chạy và tiền kiểm thành công bằng `scripts.extra_tree_configs_20261213`: `tree_d49_leaf2_gain100` session 97003, `tree_d49_leaf3_gain25` session 80983, `tree_d32_leaf2_gain25` session 60996. Tiến độ trong `reports/tree_forest_configs_20261213/<tên>/progress.json`. Không chấm Test.
- Người dùng làm rõ giới hạn 100 áp dụng cho **cả số cây rừng và độ sâu cây**, yêu cầu tìm cấu hình tối ưu trong các lượt thử. Chuẩn bị quét depth cây đơn 1..100 với leaf2/gain25 và so sánh; tiếp tục hai rừng hiện tại, rồi mở rộng số cây tới 100 theo cấu hình triển vọng. Chỉ khẳng định tối ưu trong phạm vi đã thử; không dùng Test, Validation đã có thiên lệch chọn.
- Đã chạy `scripts.sweep_tree_depth_100_20261213 --usage-id usage-48747958e9235950`, session 43370; preflight thành công, đang fit cây đủ depth 100 với leaf2/gain25 và mọi đặc trưng. Tận dụng giá trung bình lưu tại nút để tính dự đoán depth 1..100; sẽ đối chiếu depth 49/60 với hai cây được fit độc lập trước khi ghi kết quả. Tiến độ `reports/tree_depth_1_100_20261213/progress.json`. Chưa có kết quả.
- Đã hoàn tất sweep depth 1–100: depth 55 đạt MAE Validation 107,714 triệu với leaf2/gain25; cây thực tế sâu 71, depth 49/60 khớp dự đoán từ hai cây fit độc lập. Dữ liệu và điểm từng độ sâu tại `reports/tree_depth_1_100_20261213/summary.json`. Ba cấu hình bổ sung đã hoàn tất: depth49/leaf2/gain100 MAE 107,436 triệu; depth49/leaf3/gain25 113,535 triệu; depth32/leaf2/gain25 113,593 triệu. Hai rừng 47181 và 82441 tới 12 cây, checkpoint 12 cây, MAE lần lượt 99,868 và 98,554 triệu; đang tiếp tục tới 21 trước khi lựa chọn cấu hình thử tới 100. Các kết quả dùng Validation đã tái sử dụng, Test chưa được chấm.
- Đã viết `scripts/sweep_forest_100_20261213.py` để tiếp tục từ checkpoint 21 cây, tính điểm mỗi số cây tới 100, lưu riêng từng cây và dự đoán, có `--resume`, preflight dữ liệu/nhóm/preprocessing, hash script và artifact; chưa chạy script này. Rừng depth32/75% đã tới 15 cây MAE 97,143 triệu; depth49/50% tới 16 cây MAE 97,217 triệu, cả hai còn chạy. Chọn cấu hình ở cùng 21 cây trước khi chạy sweep, giới hạn hai worker theo bộ nhớ máy.
- Đã hoàn thành hai rừng ở cùng 21 cây: depth49/50%/leaf2 MAE 95,464 triệu; depth32/75%/leaf2 MAE 96,157 triệu (mốc tốt nhất riêng của rừng này là 17 cây MAE 95,986 triệu). Chọn depth49/50%/leaf2/seed42 để quét số cây 1–100 dựa trên Validation; không suy ra tối ưu mọi cấu hình. Checkpoint 21 cây tại `reports/forest_21_compare_20261213/forest_d49_f50_leaf2/forest_checkpoint.json`. Bước tiếp theo: chạy `python -m scripts.sweep_forest_100_20261213 --config forest_d49_f50_leaf2 --usage-id usage-48747958e9235950 --workers 2`, có `--resume` khi bị ngắt.
- Đã khởi chạy sweep 100 cây session `63331`, preflight và đối chiếu điểm checkpoint 21 cây thành công. Tiến độ tại `reports/forest_100_20261213/forest_d49_f50_leaf2/progress.json`; từng cây từ số 22 và dự đoán Validation được lưu riêng trong `trees/`. Chưa hoàn thành 100 cây; nếu ngắt, dùng lệnh trên kèm `--resume`, đối chiếu lại trạng thái thực tế và ledger.
- Sweep đã qua 35 cây; mốc tốt nhất tạm thời 27 cây, MAE Validation 94,713 triệu. Các mốc cập nhật theo `progress.json` và `scores.json`; đang chạy, không xem đây là kết quả cuối. Báo cáo tổng hợp đang cập nhật tại `reports/optimization_100_20261213.md`.
- Đã tới 49 cây rừng, tốt nhất tạm thời 41 cây MAE 94,143 triệu; session 63331 vẫn chạy. Đồng thời khởi chạy `scripts.sweep_tree_gain100_depth_100_20261213 --usage-id usage-48747958e9235950`, session 60734, quét depth 1–100 cho leaf2/gain100; đã preflight và đang fit, sẽ đối chiếu dự đoán depth49 với cây fit riêng. Tiến độ `reports/tree_gain100_depth_1_100_20261213/progress.json`, chưa có kết quả.
- Sweep cây gain100 đã hoàn tất: depth55 MAE Validation 107,381 triệu là tốt nhất trong độ sâu 1–100, cây thực tế sâu 70; đối chiếu depth49 với cây fit riêng thành công. Chi tiết `reports/tree_gain100_depth_1_100_20261213/summary.json`. Rừng 63331 đã qua 53 cây, vẫn chạy, tốt nhất tạm 41 cây/94,143 triệu. `reports/forest_100_20261213/.gitignore` bỏ theo dõi các ma trận và cây nặng.
- Đã khởi chạy quét bổ sung cây leaf1/gain0 ở depth 1–100 bằng `scripts.sweep_tree_leaf1_gain0_depth_100_20261213 --usage-id usage-48747958e9235950`, session 70034; đã preflight, đang fit và sẽ đối chiếu depth49 với cây fit riêng. Rừng 63331 vẫn chạy; kiểm tra `progress.json` để lấy mốc mới nhất.
- Cây leaf1/gain0 đã hoàn tất, depth58 MAE Validation 109,078 triệu là tốt nhất trong 1–100, cây thực tế sâu 84, depth49 khớp dự đoán cây fit riêng; `reports/tree_leaf1_gain0_depth_1_100_20261213/summary.json`. Rừng session 63331 đã tới 69 cây, tốt nhất tạm là 69 cây/93,772 triệu. Vẫn chưa chấm Test.
- Rừng 63331 đã tới 75 cây, tốt nhất tạm tại 74 cây/MAE 93,770 triệu trên Validation. Quá trình đang chạy tiếp tới 100, theo dõi `reports/forest_100_20261213/forest_d49_f50_leaf2/progress.json`; nếu ngắt, dùng `--resume` sau preflight. Không xem điểm tạm là kết quả cuối hoặc ước lượng Test độc lập.
- Sweep rừng 63331 hoàn tất 1–100: cấu hình depth49/50%/leaf2/split2/gain0/seed42 tốt nhất theo MAE Validation ở 74 cây, MAE 93,769840 triệu, RMSE 760,8027 triệu, R² 0,699758; 100 cây MAE 94,14549 triệu. Mốc 69 cây MAE 93,7724 triệu, chênh khoảng 2.595 đồng so với 74 cây. Kết quả đầy đủ tại `reports/forest_100_20261213/forest_d49_f50_leaf2/summary.json`, báo cáo `reports/optimization_100_20261213.md`. Chưa quét hết mọi tổ hợp, Validation đã tái sử dụng, chưa đánh giá Test. Artifact rừng gồm checkpoint 21 cây và các cây riêng, chưa tạo run CLI cho 74 cây.
- Đang tải lại và đối chiếu dự đoán từng cây của mô hình 74 cây và cây đơn depth55/gain100 bằng `scripts.verify_selected_100_20261213 --usage-id usage-48747958e9235950`, session 56483; chưa có kết quả đối chiếu cuối. Sau đó cập nhật trạng thái và báo cáo; không tạo run CLI nếu chưa chủ động triển khai.
- Đã hoàn thành đối chiếu session 56483: tải checkpoint và 53 cây tiếp theo, đối chiếu dự đoán từng cây và tính lại MAE rừng 74 cây 93,770 triệu; tải cây depth55/gain100 và tính lại MAE 107,381 triệu. Kết quả `reports/forest_100_20261213/forest_d49_f50_leaf2/verification.json`. Không chấm Test, không chạy bộ test phần mềm. Phần còn làm: nếu người dùng muốn dự đoán bằng cấu hình mới, tích hợp artifact 74 cây thành run CLI có thể dùng; tiếp theo đánh giá cấu hình đã chốt trên Test độc lập phù hợp. Các thay đổi chưa commit/push.

## Yêu cầu tiếp theo và chuẩn bị Git — 13/12/2026

- Người dùng yêu cầu xét độ sâu mỗi cây trong rừng đến 100. Lượt trước bị ngắt trước khi có kết quả mới; chưa thực hiện sweep độ sâu rừng trong lượt đó. Tiếp tục công việc này sau khi xử lý yêu cầu Git, dùng Train/Validation và bảo vệ Test như trước; phân biệt max_depth=100 với quét toàn bộ độ sâu.
- Người dùng yêu cầu đẩy code lên nhánh mới. Đã tạo nhánh `forest-tree-optimization-20261213` từ `ml-models-update-20261213`, chuẩn bị mã, notebook, báo cáo tổng hợp và tóm tắt metric. Mô hình và checkpoint nằm ngoài `data/` vẫn ở máy.
- Người dùng yêu cầu đưa cả dữ liệu lên. Thư mục `data/` gồm khoảng 11.509 tệp, 2,99 GiB, kể cả snapshot, raw, split, ledger và tập dự trữ. Đang thêm toàn bộ `data/` vào Git theo yêu cầu; `.gitattributes` giữ nguyên byte để bảo toàn hash khi checkout. Chưa hoàn tất commit/push. Các script thí nghiệm vẫn có thể yêu cầu artifact trong `reports/` và `experiments/` chỉ có trên máy.
- Đã stage đủ 11.509 tệp `data/`, đối chiếu SHA-256 hai CSV mẫu giữa Git và tệp gốc đều khớp; kho object Git nén tạm khoảng 239 MiB nhờ các tệp trùng. README hướng dẫn clone nhánh và mô tả dữ liệu. Chưa xác nhận push; GitHub có thể cảnh báo tệp trên 50 MiB. Bộ test phần mềm chưa chạy trong lượt Git.
- Đã push và xác nhận remote nhánh `forest-tree-optimization-20261213`, commit `904b532fa7eac28ebbb01b770c4c74c5b0f21b06`. GitHub chấp nhận toàn bộ dữ liệu trong `data/`, cảnh báo `data/reviews/usage-48747958e9235950/groups.json` 50,85 MiB. Các artifact mô hình/checkpoint lớn ngoài `data/` chưa được đưa lên. Không chạy test phần mềm.
- Theo yêu cầu đang chờ về độ sâu rừng tới 100: chuẩn bị `scripts/sweep_forest_depth100_20261213.py`, huấn luyện rừng max_depth=100, leaf2, 50% đặc trưng, seed42, so sánh 1–100 cây với depth49 trên cùng Train/Validation. Đây là so sánh depth49 với depth100, chưa phải sweep mọi depth. Từng cây lưu riêng, hỗ trợ `--resume`; chưa chạy và chưa có kết quả, Test tiếp tục được bảo vệ.
- Đã khởi chạy session `5701`: `python -m scripts.sweep_forest_depth100_20261213 --usage-id usage-48747958e9235950 --workers 2`; preflight thành công, đang fit. Tiến độ `reports/forest_depth100_20261213/progress.json`; nếu bị ngắt, dùng cùng lệnh với `--resume`, đối chiếu ledger và hash. Chưa có kết quả mới.
- Mã sweep depth100 và điểm neo đã đẩy bổ sung lên cùng nhánh, commit `fc05383`. Session 5701 đã đạt 12 cây: MAE depth100 96,779 triệu so với depth49 98,554 triệu ở cùng 12 cây; mốc tốt nhất tạm thời của depth100 là 11 cây/96,707 triệu. Kết quả chưa hoàn tất, không chấm Test; xem `progress.json` và `scores.json` để biết trạng thái mới nhất.
- Session 5701 đã tới 34 cây. Tại 34 cây: depth100 MAE 95,134 triệu, depth49 MAE 94,799 triệu; mốc tốt nhất tạm của depth100 là 29 cây/95,097 triệu. Đã xác nhận remote HEAD `fc05383045ae2c0e858074d9be800a82cf372e0a` chứa 11.509 tệp `data/`. Sweep còn chạy; tiếp tục đọc `progress.json`/`scores.json` và dùng `--resume` nếu phiên dừng.
- Session 5701 đã tới 50 cây: depth100 MAE 94,654 triệu (tốt nhất tạm thời ở 50 cây), depth49 MAE 94,830 triệu tại cùng 50 cây. Vẫn chạy tới 100 cây; chưa kết luận độ sâu tốt nhất, Test chưa dùng.
- Session 5701 đã tới 60 cây: depth100 MAE 94,768 triệu so với depth49 MAE 94,429 triệu ở cùng số cây; kết quả tốt nhất tạm của depth100 là 51 cây/94,598 triệu. Vẫn chạy tới 100, checkpoint mỗi cây và có thể `--resume`.
- Session 5701 đã tới 70 cây: depth100 MAE 94,308 triệu và là mốc tốt nhất tạm của cấu hình này; depth49 MAE 93,838 triệu ở cùng số cây. Thí nghiệm còn chạy tới 100, chỉ so sánh hai giới hạn depth 49 và 100, chưa quét các depth trung gian.
- Session 5701 đã tới 80 cây: depth100 MAE 94,416 triệu và depth49 MAE 93,972 triệu cùng mốc; tốt nhất tạm của depth100 là 78 cây/94,216 triệu. Tiếp tục tới 100; khi hoàn tất tổng hợp metric, xác nhận artifact và cập nhật nhánh Git.
- Session 5701 đã hoàn tất 100 cây depth100: tốt nhất trong 1–100 cây là 98 cây, MAE Validation 93,9258 triệu, RMSE 757,7685 triệu, R² 0,702148; 100 cây MAE 93,9420 triệu. Tại 98 cây depth49 MAE 94,1565 triệu; mốc tốt nhất đã thử theo MAE của depth49 là 74 cây/93,7698 triệu. Chưa quét depth rừng trung gian và chưa chấm Test. Chi tiết `reports/forest_depth100_20261213/summary.json`, báo cáo `reports/optimization_100_20261213.md`.
- Đang tải lại 98 cây được chọn và đối chiếu từng dự đoán bằng `scripts.verify_forest_depth100_20261213 --usage-id usage-48747958e9235950`, session 86618. Sau đó lưu kết quả xác nhận, commit báo cáo và script lên nhánh mới. Dataset trong `data/` đã được push; artifact cây và ma trận trong báo cáo giữ ở máy.
- Session 86618 đã hoàn tất: nạp lại 98 cây, đối chiếu từng dự đoán và tái tạo MAE 93,926 triệu. Kết quả `reports/forest_depth100_20261213/verification.json`. Đang commit các script và báo cáo lên `forest-tree-optimization-20261213`; dữ liệu `data/` đã có trên Git, các artifact cây và ma trận thực nghiệm ngoài `data/` không có trên Git. Test chưa chấm; phần tiếp theo nếu người dùng muốn xác định độ sâu tối ưu trong khoảng 1–100 là thử thêm các depth trung gian và đánh giá cấu hình chốt trên Test độc lập phù hợp.
- Đã push mã xác nhận và báo cáo depth100 lên nhánh `forest-tree-optimization-20261213` tại commit `512683e`; dữ liệu trong `car-crawler/data/` có trên Git từ commit `904b532`. Chưa đưa dữ liệu bên ngoài repository `D:/DATA` hoặc artifact mô hình ngoài `data/` lên nhánh này. Bộ test phần mềm không chạy trong lượt push; đã kiểm tra hash hai CSV và tái tạo điểm Validation của rừng 98 cây.

## Thử độ sâu rừng trung gian — 13/12/2026

- Người dùng yêu cầu thử độ sâu giữa 49 và 100 với bước 1. Chuẩn bị quét depth 49–100 và 1–100 cây bằng cách cắt từng cây của rừng depth100 đã fit; so sánh thêm 74 và 98 cây. Lưu ý đây là rừng sau cắt nhánh, **không tương đương** fit mới `max_depth` nhỏ hơn vì thứ tự sinh ngẫu nhiên đặc trưng có thể thay đổi. Sẽ fit lại một cấu hình triển vọng để kiểm tra; không suy diễn rằng đã fit 50 rừng độc lập.
- Script `scripts.sweep_pruned_forest_depths_20261213` dùng ledger `usage-48747958e9235950`, Train/Validation hiện hành, đối chiếu hash từng cây và điểm depth100, lưu checkpoint mỗi 10 cây; có `--resume`. Chưa chạy, chưa có kết quả. Test không được chấm.
- Đã chạy quét cắt nhánh session `28010` bằng `python -m scripts.sweep_pruned_forest_depths_20261213 --usage-id usage-48747958e9235950`; tiền kiểm thành công, đã qua 30 cây. Tiến độ tại `reports/forest_pruned_depths_49_100_20261213/progress.json`; vẫn đang chạy, chưa kết luận. Model sau cắt khác model fit mới.
- Quét cắt nhánh hoàn tất 100 cây ở mọi depth 49–100. Tốt nhất trong phép quét này: 98 cây, cắt tại depth80, MAE 93,924977 triệu; tại depth100 cùng 98 cây MAE 93,925777 triệu, chênh khoảng 800 đồng. Không xem số này là kết quả fit mới. Chi tiết `reports/forest_pruned_depths_49_100_20261213/summary.json`; từng depth100/prefix đã khớp kết quả cũ.
- Chuẩn bị fit rừng depth80 1–100 cây để đối chiếu. Với cùng seed/bootstrap và code gốc, 97 cây nguồn có độ sâu thực tế dưới 80 nên không bao giờ chạm điều kiện dừng mới; có thể dùng lại cấu trúc chính xác, ba cây chạm/vượt 80 cần fit lại. Script `scripts.sweep_forest_depth80_20261213` sẽ fit độc lập hai cây tái sử dụng (số 1 và 50) và so sánh toàn bộ cấu trúc; kiểm tra hash/ledger, lưu từng cây và hỗ trợ `--resume`. Chưa chạy, chưa có kết quả fit mới.
- Đã chạy `python -m scripts.sweep_forest_depth80_20261213 --usage-id usage-48747958e9235950 --workers 2`, session `38150`; tiền kiểm thành công, đang đối chiếu và fit. Theo dõi `reports/forest_depth80_refit_20261213/progress.json`; nếu ngắt dùng cùng lệnh với `--resume`. Chưa có kết quả cuối.
- Session 38150 hoàn tất: rừng fit max_depth80 tốt nhất ở 98 cây, MAE 93,960054 triệu, RMSE 756,048 triệu, R² 0,703499. Ba cây 39/75/92 fit lại, 97 cây dùng lại chính xác; fit độc lập cây 1 và 50 cho cấu trúc khớp. Session 90539 đã tải lại 98 cây và tái tạo MAE. Báo cáo cắt nhánh từng depth `reports/forest_pruned_depths_49_100_20261213/REPORT.md` và `depth_summary.csv`. Đối chiếu dự đoán tại depth 50,63,80,99 trên ba cây với cây cắt thực sự đều khớp.
- Để đáp ứng quét max_depth thực sự 50–99 bước 1, không dừng tại cắt nhánh: chuẩn bị `scripts.sweep_forest_exact_depths_20261213`. Mỗi depth xét 1–100 cây; dùng lại chính xác cây nguồn có depth thực tế nhỏ hơn giới hạn, còn lại fit lại. Depth80 dùng kết quả đã xác nhận, depth86–99 về lý thuyết bằng depth100 vì cây sâu nhất thực tế là 85. Lưu dự đoán từng cây và điểm theo depth, có `--resume`; không lưu mọi model fit mới, không chấm Test. Ước tính 1.621 lượt fit lại nếu chạy hết 50–99 sau khi trừ kết quả depth80 đã có; đây là công việc dài. Chưa khởi chạy.
- Đã khởi chạy `python -m scripts.sweep_forest_exact_depths_20261213 --usage-id usage-48747958e9235950 --workers 2` session `33551`; theo dõi `reports/forest_exact_depths_50_99_20261213/progress.json` và `results/`. Nếu bị ngắt, dùng cùng lệnh thêm `--resume`; kiểm tra ledger/source trước. Chưa có kết quả quét fit chính xác trong lượt này.
- Session 33551 đã hoàn tất các depth 85–99: tại từng depth, điểm tốt nhất là 98 cây / MAE 93,925777 triệu. Các depth 86–99 dùng lại chính xác 100 cây nguồn vì depth thực tế tối đa của chúng là 85; depth85 đã fit lại 2 cây và dùng lại 98 cây. Depth80 đã có từ lượt riêng nhưng còn chờ script quét tới. Các depth 50–84 khác chưa hoàn tất; xem `progress.json` để biết trạng thái thực tế, không coi kết quả cắt nhánh là kết quả fit độc lập.
- Quét chính xác session 33551 đã hoàn tất thêm depth84: 98 cây/MAE 93,943 triệu; depth83: 98 cây/MAE 93,878 triệu. Đang chạy depth82 và các depth tiếp theo; thời gian còn lại dài do cần fit hàng nghìn cây. Nếu tiến trình bị ngắt, dùng `python -m scripts.sweep_forest_exact_depths_20261213 --usage-id usage-48747958e9235950 --workers 2 --resume`, chỉ chạy một phiên cùng lúc. Kết quả theo depth trong `reports/forest_exact_depths_50_99_20261213/results/`; Test chưa chấm. Các script/báo cáo lượt này chưa commit/push.
- Session 33551 đã hoàn tất 20/50 depth (80–99): depth82 tốt nhất 98 cây/93,910 triệu, depth81 98 cây/93,916 triệu, depth80 98 cây/93,960 triệu; depth83 hiện tốt nhất trong nhóm này 93,878 triệu. Đã tạo bảng `reports/forest_exact_depths_50_99_20261213/REPORT.md` và `depth_summary.csv`; cập nhật bảng bằng `python -m scripts.report_forest_exact_depths_20261213`. Depth50–79 còn dang dở, tiếp tục xem progress và kết quả thực tế trước khi chạy `--resume`.
- Session 33551 đã hoàn tất depth79, MAE tốt nhất 93,990 triệu/98 cây; tổng cộng 21/50 depth (79–99). Đang chạy depth78, bảng snapshot đã cập nhật 21/50. Depth83/98 cây 93,877574 triệu là tốt nhất trong các depth 79–99 đã fit, và mốc depth49/74 cây 93,769840 triệu vẫn thấp hơn; chưa kết luận cho 50–78. Lưu ý sweep có thể cần nhiều giờ, không chạy đồng thời hai phiên; nếu tiến trình mất thì dùng `--resume`.
- Session 33551 đã hoàn tất depth78 (98 cây / MAE 93,956 triệu) và depth77 (98 cây / MAE 94,076 triệu): tổng 23/50 depth (77–99). Đã cập nhật bảng snapshot 23/50; phần còn lại 50–76 chưa hoàn tất. Tiến trình có thể vẫn đang chạy; xem `progress.json`, không khởi chạy lại đồng thời. Cần tiếp tục quét, cập nhật bảng rồi đánh giá cấu hình chọn trên Test độc lập phù hợp; chưa commit/push các script và báo cáo mới.
- Session 33551 hoàn tất depth76: tốt nhất 100 cây / MAE 94,247 triệu; tổng cộng 24/50 depth (76–99), bảng snapshot đã cập nhật. Đang tiếp tục depth75 xuống 50, số lượt fit còn lại lớn. Khi phiên dừng hoặc bị ngắt, xem trạng thái và dùng `--resume`; sau khi có kết quả mới chạy `python -m scripts.report_forest_exact_depths_20261213` để cập nhật bảng. Depth83/98 cây 93,877574 triệu vẫn tốt nhất trong nhóm 76–99; depth49/74 cây 93,769840 triệu thấp hơn. Không chấm Test; chưa commit/push công việc lượt này.
- Đã chạy trình cập nhật báo cáo nền `scripts.watch_forest_exact_depths_20261213`, PID 18800, mỗi 30 giây làm mới bảng khi progress thay đổi; tự kết thúc khi sweep hoàn tất/thất bại hoặc không cập nhật 15 phút. Quét 33551 vẫn chạy, tại thời điểm ghi đang depth75. Nếu watcher hoặc sweep bị dừng, có thể cập nhật báo cáo thủ công và chỉ dùng `--resume` khi chắc chắn không còn sweep khác chạy.

### Theo dõi quét rừng ngẫu nhiên 100 × 100

- Phạm vi: `max_depth` 100 xuống 1 và số cây 100 xuống 1, bước 1; các thông số còn lại giữ cố định. Depth 100 và 49 dùng kết quả đã có với cùng dataset, split, seed và cấu hình tương ứng. Mỗi rừng 100 cây cung cấp điểm của các tiền tố 1–100; bảng trình bày số cây giảm dần.
- Ngày 13/12/2026, lúc kiểm tra: đã xong 32/100 depth, gồm 100, 99–70 và 49; đang xử lý depth 69 trong sweep 99–50. Tạm tốt nhất depth 49 / 74 cây, MAE validation 93,769840 triệu đồng. Chưa có kết quả của 68 depth còn lại; chưa chấm Test.
- `scripts.continue_forest_grid_20261213` đang theo dõi sweep 99–50; khi sweep đó hoàn tất sẽ chạy `scripts.sweep_forest_low_depths_20261213` cho depth 48–1 với hai worker. Trình điều phối đang ở trạng thái `waiting_high`, PID 15152 lúc kiểm tra; PID có thể thay đổi. Sweep 48–1 chưa chạy thực tế và có thể gặp lỗi, cần theo dõi log và progress.
- Báo cáo tự cập nhật: `reports/forest_depths_100_to_1_20261213/REPORT.md`, bảng 10.000 tổ hợp `grid_scores.csv`, trạng thái `queue_progress.json`. Tiến độ sweep cũ tại `reports/forest_exact_depths_50_99_20261213/progress.json`. Validation được dùng nhiều lần nên điểm lựa chọn không phải ước lượng độc lập.
- Nếu tiến trình hoặc máy dừng, đối chiếu hai file progress, log, PID và lock trước khi chạy lại; không chạy trùng. Nếu sweep depth 99–50 chưa hoàn tất và chắc chắn đã dừng, chạy `python -m scripts.sweep_forest_exact_depths_20261213 --usage-id usage-48747958e9235950 --workers 2 --resume`. Sau khi xác nhận controller cũ không còn chạy, có thể xóa đúng file lock mồ côi `reports/forest_depths_100_to_1_20261213/orchestrator.lock` rồi chạy `python -m scripts.continue_forest_grid_20261213`; controller sẽ chờ sweep cũ hoặc tự dùng `--resume` cho sweep thấp. Kiểm tra không có tiến trình sweep thấp còn hoạt động trước đó. Máy ngủ hoặc tắt sẽ dừng tiến trình; không có lịch tự chạy lại.

- Cập nhật 13/12/2026 lúc 16:29 UTC+7: hoàn tất 35/100 depth, đang chạy depth 66, tốt nhất tạm thời vẫn 49/74 cây. Người dùng yêu cầu kiểm tra mỗi 5 phút và báo khi xong. Đã chạy nền `python -m scripts.notify_forest_completion_20261213` (PID thực tế 18660, launcher 18856 lúc khởi chạy). Script đọc `queue_progress.json` mỗi 300 giây, kiểm tra đủ 10.000 cấu hình trước khi hiện hộp thoại Windows khi hoàn tất; cũng báo khi controller ghi trạng thái lỗi. Theo dõi tại `notification_progress.json` và `notify_stderr.log` trong thư mục báo cáo. Đã xác nhận kiểm tra đầu tiên thành công; chưa thể kiểm tra hộp thoại hoàn tất vì sweep chưa xong. Đây là thông báo tại máy, không phải tin nhắn tự động trong hội thoại. Nếu máy ngủ/tắt, monitor cũng dừng; trước khi khởi chạy lại, kiểm tra PID và xóa đúng `notification.lock` chỉ khi chắc chắn monitor cũ đã dừng.

- Đã rà soát 76 file Python trực tiếp trong `scripts/`, import tĩnh và README; phân loại đầy đủ trong `reports/script_inventory_20261213.md`: 8 file gắn với lượt quét đang chạy hoặc phụ thuộc, 43 file thí nghiệm/đánh giá/lưu model, 19 file dữ liệu, 6 file Colab/demo/package. Đây là kiểm kê theo mục đích, không xác nhận an toàn xóa. Mã thuật toán nằm trong `car_price_ml/models/`; pipeline ML vẫn import `car_crawler.pipelines.normalizer` và `csv_writer`. Không sửa, di chuyển hay xóa script. Lúc rà soát sweep đang xử lý depth 66, monitor tiếp tục hoạt động; chưa chạy kiểm thử phần mềm.

- Theo dõi lúc 18:04 ngày 13/12/2026 UTC+7: 38/100 độ sâu đã hoàn tất, đang chạy depth 63, đã xử lý 50/100 cây. Tạm tốt nhất là depth 49, 74 cây, MAE Validation 93,769840 triệu đồng. Controller chờ sweep cao xong để tiếp tục 48–1. Monitor PID 18660 đã cập nhật lần kiểm tra lúc 18:04:17, không thấy lỗi trong log; thông báo Windows chỉ xuất hiện khi hoàn tất hoặc controller lỗi. Chưa đánh giá Test.

- Theo dõi lúc 19:20 ngày 13/12/2026 UTC+7: 41/100 độ sâu hoàn tất, đang chạy depth 60 với 32/100 cây; controller và monitor 5 phút còn hoạt động. Cấu hình tốt nhất tạm thời theo MAE Validation đã chuyển sang depth 62 / 51 cây: MAE 93,727306 triệu, RMSE 769,097352 triệu, R² 0,693175. So với depth 49 / 74 cây, MAE thấp hơn khoảng 42.535 đồng nhưng RMSE cao hơn; khác biệt nhỏ và Validation đã được dùng nhiều lần. 59 độ sâu còn lại chưa hoàn tất, chưa đánh giá Test. Xem `reports/forest_exact_depths_50_99_20261213/results/depth_062.json` và báo cáo grid tự cập nhật.

- Theo dõi lúc 20:28 ngày 13/12/2026 UTC+7: đã hoàn tất 43/100 độ sâu (4.300/10.000 cấu hình), đang chạy depth 58, xử lý 4/100 cây; 57 depth còn lại chưa hoàn tất. Tốt nhất tạm thời theo MAE Validation là depth 60 / 51 cây, MAE 93,414337 triệu đồng. Controller và monitor theo progress vẫn hoạt động; Validation đã dùng nhiều lần, chưa chấm Test. Tỷ lệ cấu hình hoàn tất không tương ứng trực tiếp với tỷ lệ thời gian đã chạy.

- Theo dõi lúc 22:07 ngày 13/12/2026 UTC+7: hoàn tất 44/100 độ sâu (4.400/10.000 cấu hình), đang xử lý depth 57, 82/100 cây; tốt nhất tạm thời vẫn là depth 60 / 51 cây với MAE Validation 93,414337 triệu đồng. Monitor đã kiểm tra lúc 22:04 và controller vẫn ghi `waiting_high`. Validation không độc lập, Test chưa chấm.

- Lúc 22:14 ngày 13/12/2026 UTC+7, depth 57 đạt 92/100 cây. Dựa trên thời gian các depth 59 và 58 (khoảng 47,5 và 55,5 phút), phần còn lại có thể mất cỡ 26–51 giờ với giả định 50–60 phút/depth 56–50 và trung bình 25–55 phút/depth 48–1; chưa đo depth thấp, nên chỉ là kịch bản thô, không đảm bảo. Ở độ sâu cao phần lớn cây được tái sử dụng, nên 44% cấu hình không phản ánh tỷ lệ thời gian. Nếu máy ngủ/tắt hoặc sweep lỗi thì thời gian tăng; controller/monitor tiếp tục hoạt động lúc kiểm tra.

- Kiểm tra khả năng tăng tốc lúc 22:17 ngày 13/12/2026: NVIDIA GeForce RTX 4060 Laptop GPU 8.188 MiB VRAM, còn khoảng 7.020 MiB tại lúc đo, driver 572.83; RAM hệ thống 7,25 GiB, đang dùng khoảng 90%, còn 0,67 GiB tại lúc đo, 16 CPU logic. Các số này thay đổi theo tải. Mã cây hiện tại dùng NumPy và chạy CPU, CuPy chưa cài; không có chuyển đổi GPU tự động. Tăng số worker ngay khi RAM thấp có nguy cơ gây swap hoặc lỗi; chưa thay đổi tiến trình. Dùng GPU cần một cài đặt và đối chiếu riêng, có thể khác số học/kết quả, cần cân nhắc ràng buộc môn học tự cài bằng Python và NumPy. Lượt quét và monitor vẫn chạy.

- **Quyết định mới nhất, thay thế kế hoạch tự chạy tiếp depth 1–48:** người dùng chọn tập trung depth 49–65, số cây 1–100. Tổng hợp căn cứ tại `reports/forest_narrowing_20261213.md`. Lúc 22:21 ngày 13/12 đã xong 10/17 depth ưu tiên, còn 50–56; depth 56 đang chạy. Tốt nhất tạm thời depth 60 / 51 cây, MAE Validation 93,414337 triệu; các mức thấp hơn 49 chưa xét. Không kết luận tối ưu toàn dải 1–100.
- Đã cập nhật `scripts.continue_forest_grid_20261213` để sau khi sweep 50–99 hiện tại hoàn tất, ghi `complete_narrowed` và không tự khởi động sweep 1–48. Đã cập nhật `scripts.notify_forest_completion_20261213` để xác nhận đủ 1.700 tổ hợp depth 49–65 trước khi hiện thông báo Windows. Controller chạy lại PID 7324, monitor PID 10548 lúc kiểm tra; controller `waiting_high`, monitor `monitoring`, log stderr trống. Chưa chạy kiểm thử phần mềm hoặc thử hộp thoại hoàn tất; trạng thái chuyển `complete_narrowed` chỉ có thể xác nhận sau khi sweep hoàn tất. Không đổi hoặc dừng tiến trình huấn luyện high, giữ kết quả và khả năng resume. Nếu controller/monitor bị ngắt cần đối chiếu PID và lock như trên trước khi khởi chạy lại; bản script hiện tại sẽ dừng ở phạm vi thu hẹp.

- Cập nhật sau yêu cầu mới nhất: đã dừng monitor thông báo Windows PID 10548, xóa `scripts/notify_forest_completion_20261213.py`, bytecode tương ứng và `notification.lock`; `notification_progress.json` được ghi `stopped_by_user`. Không còn thông báo Windows; không tạo lại monitor. Người dùng muốn GPT-6.1 Terra tự cập nhật trong chat mỗi 5 phút, nhưng phiên hiện tại không có công cụ tạo lịch và công cụ lịch mô tả tần suất tối đa một lần mỗi giờ; chưa tạo lịch hoặc thiết lập mô hình tự chạy. Cần nói rõ giới hạn này khi tiếp tục. Sweep vẫn chạy depth 56, 20/100 cây lúc 22:26; controller tiếp tục tạo báo cáo, sẽ kết thúc ở phạm vi 49–65.

- **Quyết định mới nhất:** người dùng chọn dừng sau khi chạy xong depth 56, thu hẹp vùng 56–62, giữ depth 49 làm đối chứng; depth 50–55 chưa được thử. Đã chỉnh và khởi động lại controller `scripts.continue_forest_grid_20261213`, PID 7192 lúc 22:32, quan sát sweep PID launcher 19312 / leader 10856, xác nhận quan hệ tiến trình và thời điểm tạo. Controller chờ file kết quả depth 56 hoàn chỉnh, xác nhận danh tính tiến trình rồi dùng `taskkill /T /F` để dừng cây tiến trình và ghi trạng thái `stopped_after_depth56`, `complete_narrowed`. Kết quả depth 56 và các depth đã xong được giữ; một phần depth 55 có thể đã bắt đầu trước khi dừng. Cơ chế dừng thực tế chưa chạy nên chưa xác nhận thành công, cần kiểm tra queue_progress, progress và PID. Nếu danh tính tiến trình thay đổi, controller từ chối dừng và ghi lỗi; xử lý thủ công an toàn. Không có thông báo Windows hay lịch chat. Lúc 22:32 đã xong 6/7 depth trong vùng, depth 56 đạt 32/100 cây. Tiến độ và kết quả tại `reports/forest_depths_100_to_1_20261213/REPORT.md`; phân tích tại `reports/forest_narrowing_20261213.md`.

- Controller đã được khởi động lại lần nữa sau khi sửa cập nhật số depth hoàn tất; PID hiện ghi trong `queue_progress.json` là 22728 lúc 22:33, trạng thái `waiting_high`. PID cũ 7192 không còn là controller hiện tại. Chưa xác nhận nhánh dừng vì depth 56 vẫn đang chạy.

- Lúc 22:35 ngày 13/12/2026 UTC+7, depth 56 xử lý 38/100 cây, 6/7 depth ưu tiên đã hoàn tất; ước tính thô còn khoảng 25–40 phút nếu tốc độ giữ gần hiện tại. Lượt quét và controller đang chạy, nhánh tự dừng ở depth 56 chưa được xác nhận; không có thông báo tự động.

- Lúc 22:41 ngày 13/12/2026 đã tái tính MAE Validation cho các tiền tố 1–52 cây của depth 56 từ prediction đã lưu, với kiểm tra fingerprint, source hash, split, nhóm được bảo vệ và hash các prediction; cây nguồn 18/25/52 được dùng lại vì chưa đạt depth 56. Tốt nhất tạm thời của depth 56 trong 1–52 cây là 31 cây, MAE 95,592967 triệu; depth 56/52 cây 95,972517 triệu, cao hơn depth 60/51 cây 93,414337 triệu. Các số cây 53–100 của depth 56 chưa hoàn tất, không thể loại depth 56. Phân tích tại `reports/forest_narrowing_20261213.md`. Đã hỏi người dùng chọn tiếp tục đủ 100 cây hay dừng ngay; tới khi có phản hồi vẫn giữ sweep chạy và controller dừng sau depth 56.

- Lúc kiểm tra 22:53 ngày 13/12, sweep thất bại tại depth 56, đã xử lý 70/100 cây (65 cây fit, 5 tái sử dụng) do `PermissionError [WinError 5]` khi `os.replace` file progress; không khẳng định nguyên nhân cụ thể, có thể là xung đột truy cập tạm thời trên Windows. Các checkpoint còn nguyên. Đã tạo wrapper `scripts.resume_forest_exact_robust_20261213` chạy lại sweep gốc với `--resume` tương đương và retry khi ghi JSON bị lỗi Windows tạm thời; không thay đổi source hash của mô hình hay hash script sweep gốc. Controller đọc JSON với share-delete để giảm xung đột và nhận PID sweep qua tham số. Đã khởi chạy lại sweep launcher PID 19440 / leader 24176 và controller PID 24456; preflight qua, phát lại 99–57 và trở lại depth 56 / 70 cây lúc 22:55–22:56, trạng thái `fitting`, hai stderr rỗng. Chưa quan sát cây 71 hoàn tất tại lúc ghi; chưa xác nhận cơ chế dừng cuối. Theo dõi `reports/forest_exact_depths_50_99_20261213/resume_stderr.log`, progress và queue. Tính đến lúc này không có thông báo tự động. Nếu cần khởi động lại, kiểm tra tiến trình và lock; controller cần PID launcher/leader thực tế, không dùng mặc định PID cũ. Không chạy nhiều sweep đồng thời.

- Lúc 22:57, sweep đã tiến từ 70 lên 74/100 cây ở depth 56 sau khi khởi động lại; controller vẫn `waiting_high`, stderr resume trống. Chưa quan sát nhánh dừng cuối.

- Lúc 23:04 ngày 13/12, depth 56 đã xử lý 86/100 cây; 6/7 độ sâu trong vùng 56–62 đã hoàn tất, controller vẫn `waiting_high`, log resume và controller không có lỗi mới. Với tốc độ gần nhất khoảng hai cây mỗi 70–80 giây, ước tính còn khoảng 8–12 phút; chỉ là ước tính, nhánh dừng cuối chưa được xác nhận. Kết quả tốt nhất tạm thời vẫn depth 60/51 cây, MAE Validation 93,414337 triệu.

- Lúc 23:17 ngày 13/12, đã hoàn tất 7/7 depth (700 cấu hình) trong vùng 56–62, n_estimators 1–100. Depth 56 tốt nhất 87 cây / MAE Validation 95,450311 triệu; tốt nhất toàn bộ cấu hình đã có là depth 60 / 51 cây, MAE 93,414337 triệu, RMSE 751,158654 triệu, R² 0,707321. Validation đã dùng nhiều lần; chưa chấm Test trong sweep. Đây không là tối ưu trên toàn bộ dải 1–100.
- Controller tự dừng gặp `taskkill ERROR: Access denied` sau khi depth 56 đã lưu, khiến depth 55 chạy tiếp một phần. Đã xác minh PID và thời điểm tạo của đúng cây tiến trình; dùng `Stop-Process` dừng sweep launcher 19440 / leader 24176 và hai worker, xác nhận chúng không còn chạy. Có prediction checkpoint partial depth 55 nhưng chưa có kết quả đầy đủ. Đã ghi progress `stopped_after_depth56` và queue/report `complete_narrowed`, lưu `previous_controller_error` để truy vết. Phần quét đã kết thúc; không có thông báo tự động. Báo cáo `reports/forest_depths_100_to_1_20261213/REPORT.md`, phân tích `reports/forest_narrowing_20261213.md`.

- Rà soát lại file không thuộc thuật toán và pipeline huấn luyện/dự đoán trực tiếp theo yêu cầu: 76 file Python trực tiếp trong `scripts/`; đã cập nhật `reports/script_inventory_20261213.md` để phản ánh wrapper resume mới, lượt quét đã dừng và controller không còn tự gọi sweep depth thấp. Cần phân biệt script dữ liệu, Colab, báo cáo, thí nghiệm với code thuật toán, vì nhiều script có phụ thuộc lẫn nhau hoặc được README dùng. `reports/.../predictions/depth_058/tree_002.json` là metadata seed/index/hash prediction, `.npy` là dự đoán Validation, không phải code hay cây model đầy đủ. Đã đọc source/import/README và kiểm tra đường dẫn, không chạy kiểm thử; không xóa/di chuyển file.

- Đã kiểm tra lại thông báo Windows: script `scripts/notify_forest_completion_20261213.py` không còn, các PID monitor đã ghi 10548/18660 không tồn tại, `notification_progress.json` là `stopped_by_user`. Tìm các API thông báo desktop phổ biến trong script/package/notebook hiện có không thấy kết quả; đây là tìm kiếm tĩnh theo từ khóa, không khẳng định đã kiểm tra mọi ứng dụng hoặc lịch hệ thống của máy.

- Rà soát cấu trúc toàn dự án theo yêu cầu: chưa thấy thư mục gốc nào chắc chắn thuộc dự án khác. Các phần không cần trực tiếp cho dự đoán gồm cache `__pycache__`/`.pyc`, log chạy, file trạng thái thông báo Windows cũ; log/metadata có thể cần để truy vết. `reports/`, `scripts/`, notebook, crawler, tests và tài liệu cũ vẫn có liên quan đến thu thập, huấn luyện, thực nghiệm, chia sẻ hoặc tái tạo. `.venv/` là môi trường có thể cài lại nhưng các lệnh hiện tại dùng đường dẫn này. Không xóa file; chưa kiểm tra hết nội dung dữ liệu hoặc mọi file trong các thư mục.

- Người dùng yêu cầu push toàn bộ dự án và dữ liệu lên nhánh riêng. Đã tạo nhánh `full-project-data-20261213` từ `forest-tree-optimization-20261213`, chuẩn bị đưa `data/`, `reports/`, `experiments/`, `saved_models/` và source vào commit. Sáu artifact trên 100 MiB được khai báo Git LFS trong `.gitattributes`; `.venv/`, cache Python và thông tin đăng nhập không đưa lên. Lúc ghi đang chuẩn bị stage, chưa commit/push; cần kiểm tra kết quả thực tế và dung lượng/quota LFS.

- Đã stage source, kết quả, model, toàn bộ `data/`, `experiments/`, `saved_models/`, `reports/` gồm file bị ignore; tổng 3.795 file thay đổi so với nhánh cha, dữ liệu trong `data/` có phần đã nằm ở commit trước. Giữ byte chính xác bằng `.gitattributes` cho artifact và script; sáu file trên 100 MiB đã stage qua LFS. Tiếp theo kiểm tra nội dung stage, commit và push nhánh; nếu push LFS lỗi quota hoặc quyền thì giữ nguyên worktree và báo rõ.

- Đã push thành công commit `88ca5f522dd1adaf148f12e56859444a3056d833` lên `origin/full-project-data-20261213` và đối chiếu SHA trên remote; Git LFS tải xong 6/6 artifact (khoảng 907 MB). GitHub cảnh báo một số file Git thông thường lớn hơn mức khuyến nghị 50 MiB nhưng chấp nhận push. Trên nhánh có 11.509 file `data/`, 206 file `experiments/`, 13 file `saved_models/`, 3.575 file `reports/`; `.venv/` và cache Python không đưa lên. Máy nhận cần cài Git LFS để tải 6 artifact. Lệnh `git status` sạch trước khi ghi mục này; cần commit/push cập nhật điểm neo và xác nhận SHA cuối.

## Báo cáo và slide cuối kỳ Nhóm 23 — 14/12/2026

- Yêu cầu: báo cáo `Group23_Baocao.pdf` tối đa 25 trang; slide `Group23_Slide.pdf` tối đa 15 slide, trình bày 10 phút; có liên kết mã nguồn và kết quả thực nghiệm.
- Đã tạo tại `reports/final/`: **báo cáo 21 trang A4**, **14 slide 16:9**, bản nguồn `.tex`, 11 biểu đồ (PDF/PNG), `Group23_ThuyetTrinh.md` có lịch 600 giây và 5 câu hỏi đáp. Giữ nguyên đề tài/thành viên Nhóm 23 từ báo cáo tiến độ; bổ sung công thức, dữ liệu đa nguồn, cleaning, split, preprocessing, thuật toán, kết quả, sai số, tái lập và giới hạn.
- Dữ liệu báo cáo: `used-cars-v1-d35c47b5b4f3a7ac`, 39.431 accepted và 1.564 loại/cách ly riêng; split `group-3a65f6f44dbb8282`: Train 32.564 / Validation 4.496 / Test hồi cứu 2.371. Không ghi nhầm tỷ lệ hiện tại thành 70/15/15. Preprocessing thực nghiệm dùng **ngưỡng category 50**, 359 feature; trung vị km Train 62.000.
- Đã đối chiếu artifact: Forest 51 cây/depth 60 MAE Validation 93,414337 triệu; Tree depth55/leaf2/gain100 MAE107,380838; KNN k5/distance MAE110,119521; linear log không Ridge154,283386/Ridge1e-5 154,354293. Forest giảm MAE **64,52%** so baseline nhóm263,319092. Có 46 depth hoàn chỉnh/4.600 tổ hợp; depth55 partial không tính hoàn tất.
- `build_assets.py` khôi phục dự đoán Forest từ prediction từng cây (dùng lại source depth100 đúng các cây không đổi) và KNN weighted theo observation_id, khớp MAE/RMSE đã lưu. Dựng thêm phân tích Validation theo nhóm giá/km thiếu, median/P90/tỷ lệ ±20%; **không fit model và không chấm Test**. `report_evidence.json` ghi số và hash nguồn; `evidence_results.json` ghi audit artifact.
- Kiểm tra tài liệu: `build_documents.py` dựng hình, XeLaTeX hai lượt/PDF rồi `verify_documents.py`; **đạt** giới hạn số trang, đủ 5 thành viên/MSSV, số liệu, hyperlink Colab/kết quả, không có overfull hoặc missing glyph. Đã render xem trước toàn bộ trang/slide và xem phóng to trang công thức/slide dữ liệu. Bằng chứng `reports/final/verification.json`. Không chạy lại test suite crawler/ML.
- Liên kết chính mã nguồn vẫn là Colab Drive của nhóm; liên kết kết quả trỏ `.../tree/full-project-data-20261213/reports`. Thử truy cập remote không thành công từ môi trường này nên **chưa xác minh quyền xem/đồng bộ notebook Drive**. PDF có hyperlink thật, không khẳng định notebook đã chứa mọi artifact mới.
- Giới hạn ghi rõ: Validation dùng nhiều lần, Test hồi cứu không độc lập, km cao chỉ gắn cờ (max97.680.000km), giá max66tỷ cần audit, Forest winner chưa có full CLI bundle, log-linear chưa vào predict. KNN weighted có run CLI `20261212T182027_70d68c46`.
- Lệnh tái lập từ repo: `& '.\.venv\Scripts\python.exe' reports\final\build_documents.py`; cần XeLaTeX/Arial và Poppler (`pdfinfo`, `pdftotext`). Chỉ kiểm tra PDF: `& '.\.venv\Scripts\python.exe' reports\final\verify_documents.py`.
- Git lúc bắt đầu sạch, HEAD `c0fdc31dc34e9ced17bd04951f49435614d29cfc` trên `full-project-data-20261213`. Báo cáo/slide mới và điểm neo **chưa commit/push** trong lượt này. Tiếp theo: người dùng đọc hai PDF, kiểm tra quyền xem Colab/kết quả bằng tài khoản giảng viên và tập trình bày theo lời dẫn. Không có tiến trình train/crawl được khởi động trong lượt lập báo cáo.

### Push bộ báo cáo — 14/12/2026

- Người dùng yêu cầu push lên Git; dùng nhánh hiện tại `full-project-data-20261213`, remote `Kalash1022/used-car-price-prediction`. Phạm vi thay đổi là `reports/final/` và điểm neo; không sửa model/dataset.
- Đã kiểm tra hash hai PDF khớp `verification.json`, toàn bộ artifact mới khoảng 2,41 MB, không có file trên 100 MiB. Cache Matplotlib, previews, log và file trung gian LaTeX được ignore. Đang commit/push, phải đối chiếu SHA remote trước khi kết luận đã xong; không chạy lại huấn luyện hoặc test suite trong lượt push.
- Đã push thành công commit báo cáo `9ef5c1153f1f9b06d069cd07f6716dae3f376072` lên `origin/full-project-data-20261213`; `git ls-remote` trả đúng SHA. Commit gồm 37 file, có hai PDF, lời thuyết trình, bản nguồn, figure, script tái lập và bằng chứng. Worktree sạch sau push. Kết nối trong sandbox thất bại; đã push và xác minh qua quyền mạng mở rộng được duyệt. Điểm neo này được commit/push bổ sung để ghi nhận trạng thái đã hoàn thành.

### Bìa báo cáo HUST — 15/12/2026

- Người dùng yêu cầu báo cáo theo mẫu bìa HUST đã gửi. Đã sửa trang bìa `reports/final/Group23_Baocao.tex` và dựng lại `Group23_Baocao.pdf`: bố cục căn giữa, logo, tên trường, môn Học máy, đề tài và 5 thành viên. Logo `reports/final/hust_logo.png` tải từ `https://hust.edu.vn/uploads/sys/logo-dhbk-1-02_130_191.png`. Chưa có căn cứ chọn viện/khoa hoặc tên giảng viên; phần giảng viên để trống để nhóm điền.
- Đã biên dịch XeLaTeX hai lần và chạy `reports/final/verify_documents.py`: báo cáo 21/25 trang, slide 14/15, 5 tên/MSSV, hyperlink và số liệu chính hợp lệ; không có overfull hoặc missing glyph trong log. Đã xem ảnh trang bìa; so sánh text trích xuất từ trang 2 đến cuối với PDF ở commit HEAD: trùng byte. Không huấn luyện hoặc chấm Test; slide không sửa.
- Thay đổi gồm PDF, TeX, logo, README, `verification.json` và điểm neo; **chưa commit/push**. Cần xác nhận giảng viên và viện/khoa trước khi bổ sung vào bìa nếu nhóm muốn; kiểm tra quyền xem các link trước khi nộp.

### Sửa báo cáo theo góp ý nhóm — 15/12/2026

- Đã đọc `C:\Users\Admin\Downloads\sửa báo cáo.docx` gồm nội dung văn bản và 7 ảnh; người dùng gửi lại ảnh và xác nhận tên học phần **IT3190 - Nhập môn Học máy và khai phá dữ liệu**.
- Đã ghi mã và tên môn đầy đủ trên bìa và đầu trang, giữ bìa HUST; chuyển khung Phạm vi/Phương pháp/Sản phẩm cùng liên kết Colab sang trang 2; trình bày tóm tắt theo đầu mục, bỏ chú thích nhỏ dưới mục lục. Năm thành viên và thông tin thực nghiệm giữ nguyên.
- Đã tạo 5 liên kết nội bộ từ mục lục, kiểm tra `pdfinfo -dests` trỏ trang 3, 7, 10, 15, 19 khớp số trang; đổi các bước trong sơ đồ thành động từ, thay cụm 'đánh giá có kiểm soát' bằng đánh giá Validation và phân tích sai số, bỏ dòng nguồn ngay dưới sơ đồ. Đổi mục 2 thành mô tả các trường, rút mã dataset khỏi đoạn mở đầu, ghi rõ số tin theo nguồn; ID dữ liệu còn ở mục tái lập.
- Đã giải thích tập Test tách lại từ Validation lịch sử, chưa độc lập; sửa các cụm dịch gượng và thuật ngữ tiếng Anh có cách diễn đạt thông dụng trong các phần đã rà soát, giữ thuật ngữ/định danh cần thiết. Câu cuối tài liệu góp ý kết thúc ở 'đoạn gồm quan sát từ đâu thì ghi', chưa rõ nội dung muốn thay; đã hỏi người dùng và chờ hướng dẫn thêm.
- Đã dựng PDF XeLaTeX 2 lượt, kiểm tra `verify_documents.py`: báo cáo 21/25 trang, 5 thành viên, số liệu, link Colab và kết quả, không có tràn khung hoặc thiếu glyph; kiểm tra 5 đích mục lục và xem ảnh bìa/trang 2. Không huấn luyện hoặc chấm Test. Slide chưa chỉnh trong lượt này; bìa slide hiện còn dòng 'môn Học máy' rút gọn và Test hồi cứu nên cần đồng bộ khi người dùng yêu cầu sửa slide.
- Các file thay đổi chưa commit/push. Phần giảng viên hướng dẫn và viện/khoa chưa có thông tin xác nhận. Chưa xác minh quyền truy cập Colab/Git bằng tài khoản giảng viên.

### Bỏ mục giảng viên hướng dẫn — 15/12/2026

- Theo yêu cầu người dùng, đã bỏ dòng giảng viên hướng dẫn trên bìa `reports/final/Group23_Baocao.tex`, xuất lại PDF và sửa README cho đúng. Tên học phần IT3190 và 5 thành viên vẫn có trên bìa.
- Đã chạy XeLaTeX 2 lần và `verify_documents.py`: báo cáo 21 trang, đủ thông tin nhóm, số liệu và hyperlink; 5 đích mục lục vẫn ở trang 3/7/10/15/19, bìa không còn dòng giảng viên. Slide không sửa, không chạy huấn luyện. Các thay đổi báo cáo hiện chưa commit/push.

### Chuyển liên kết mã nguồn báo cáo sang GitHub — 15/12/2026

- Theo yêu cầu, đã thay hai liên kết mã nguồn Colab trong báo cáo bằng `https://github.com/Kalash1022/used-car-price-prediction/tree/full-project-data-20261213`; liên kết kết quả trỏ đến thư mục `reports` trên cùng nhánh. Phần mô tả notebook Colab vẫn giữ như thông tin sản phẩm, không gắn làm đường dẫn mã nguồn trong báo cáo. Slide vẫn dùng link Colab theo bản cũ.
- Sửa `verify_documents.py` để kiểm tra nguồn GitHub trong báo cáo và nguồn Colab trong slide, cập nhật README; dựng báo cáo 2 lượt, verify thành công: 21 trang, 5 thành viên, số liệu, hyperlink nguồn/kết quả, 5 đích mục lục ở trang 3/7/10/15/19; `pdfinfo -url` không còn link Colab trong báo cáo. Chưa xác minh quyền xem GitHub của giảng viên. Thay đổi ở máy chưa commit/push; không huấn luyện hoặc chấm Test.

### Sửa phần dữ liệu trang 4 — 15/12/2026

- Đã sửa `Group23_Baocao.tex` theo ảnh góp ý: nêu ba website và số tin, gắn hyperlink, diễn giải giới hạn giai đoạn thu thập; bỏ đoạn cấu hình crawl và câu nhắc DATA dễ gây nhầm. Đổi tên/vai trò nhóm hãng-dòng, năm-số km và truy vết; viết lại cách giữ dữ liệu gốc, tạo bản dẫn xuất, lưu manifest và đối chiếu hash; bỏ dòng nguồn cuối trang 4.
- Đếm trực tiếp `observations.csv`: 18.118 URL `bonbanh.com`, 16.318 `xe.chotot.com`, 4.995 `oto.com.vn` = 39.431. Đối chiếu manifest/README và mã tiền xử lý cho phần truy vết, quản lý phiên bản, tuổi xe và kilomet. Không khẳng định mọi tin đều có HTML gốc hoặc cùng quy trình crawl.
- Đã dựng PDF hai lượt, chạy `verify_documents.py` đạt, báo cáo 21 trang, link nguồn/kết quả, số liệu chính và năm thành viên hợp lệ; `pdfinfo -url` xác nhận 3 link nguồn trang 4, các đích mục lục vẫn trang 3/7/10/15/19, đã xem ảnh trang 4. Không huấn luyện hoặc chấm Test. Thay đổi chưa commit/push.

### Đồng bộ font và tăng cỡ chữ báo cáo — 15/12/2026

- Theo yêu cầu, đã chuyển font phần chữ của báo cáo sang Times New Roman cho đồng bộ bìa và tăng cỡ chữ nội dung từ 11 pt lên 12 pt. Font công thức và Consolas cho code vẫn giữ theo mục đích hiển thị. Tạo lại 6 biểu đồ của báo cáo bằng Times New Roman, font cơ sở 11 pt, tại `reports/final/figures_report_times/`; các hình và slide cũ giữ nguyên.
- Điều chỉnh `build_assets.py` hỗ trợ biến `CAR_REPORT_FIGURES_ONLY=1` và `build_documents.py` dựng thêm hình cho báo cáo; cập nhật lệnh tái tạo tại báo cáo và README. Không fit model hoặc chấm Test.
- Đã biên dịch XeLaTeX hai lượt, chạy `verify_documents.py` thành công: báo cáo 21/25 trang, không tràn khung hoặc thiếu glyph, 5 thành viên, số liệu và link đều hợp lệ; `pdffonts` xác nhận Times New Roman đã nhúng; 5 đích mục lục vẫn ở trang 3/7/10/15/19. Đã render và xem tổng quan cả 21 trang. Thay đổi ở máy chưa commit/push.

### Chỉnh tóm tắt nguồn dữ liệu và giới hạn — 15/12/2026

- Theo góp ý, đã bổ sung link trực tiếp `bonbanh.com`, `xe.chotot.com`, `oto.com.vn` vào mục Dữ liệu tại trang 2. Viết lại giới hạn: Validation dùng nhiều lần nên điểm có thể lạc quan; Test 2.371 tin tách từ Validation cũ đã dùng trong quá trình phát triển, cần đánh giá thêm bằng dữ liệu mới độc lập.
- XeLaTeX 2 lượt và `verify_documents.py` thành công; báo cáo 21 trang, `pdfinfo -url` xác nhận đủ ba link ở trang 2 và trang 4, đích mục lục không đổi; đã xem lại ảnh trang 2. Không huấn luyện hay chấm Test. Các thay đổi vẫn chưa commit/push.

### Sửa liên kết và giải thích bảng dữ liệu — 15/12/2026

- Theo góp ý ảnh, đổi lại liên kết mã nguồn trong báo cáo về notebook Colab nhóm `https://colab.research.google.com/drive/13R2ukwseLZwsLlc3v3GgwMae88LEeljs?usp=sharing`; giữ link GitHub tới kết quả. README và `verify_documents.py` được cập nhật. Chưa xác minh quyền truy cập hoặc chạy notebook Colab trên Drive; notebook là snapshot có thể chưa đồng bộ với repo.
- Sơ đồ ghi gắn cờ bất thường và cách ly mẫu xung đột; hai thao tác khác nhau. Bảng giải thích rõ dung tích thiếu là chưa biết, trạng thái không áp dụng cho dung tích động cơ đốt trong của xe điện; đổi 'Phạm vi' thành 'Tình trạng xe' và diễn giải lọc xe cũ; thay 'cờ chất lượng' bằng dấu hiệu cần kiểm tra/thông tin bổ sung và vị trí dữ liệu nguồn.
- Đã đối chiếu `car_price_ml/data.py`, `preprocessing.py`, `feature_policy_20261211.py`; biên dịch XeLaTeX hai lượt và chạy `verify_documents.py` thành công: báo cáo 21 trang, hyperlink Colab/kết quả và 5 đích mục lục hợp lệ, không tràn khung; đã xem lại trang 3 và 4. Không huấn luyện hoặc chấm Test; các thay đổi chưa commit/push.


### Rà soát cách diễn đạt và trình bày báo cáo — 15/12/2026

- Đã đọc bản PDF 21 trang hiện tại và đối chiếu một số công thức, số liệu với mã nguồn và kết quả đã lưu; chưa sửa báo cáo.
- Cần xem lại: trang 6 gộp ô dung tích để trống của xe điện vào tỷ lệ thiếu; trang 7 cần mô tả đúng giới hạn sổ theo dõi; trang 11 làm rõ số bước tương đương; các trang 5, 10–15 và 17–21 cần giải thích thuật ngữ, cải thiện biểu đồ, lệnh và đường dẫn. Validation đã được dùng nhiều lần; Test lịch sử chưa thay thế tập độc lập mới.
- Tiếp theo: người dùng chọn góp ý cần áp dụng; giữ các thay đổi báo cáo chưa commit. Không chạy huấn luyện hay chấm Test.

### Làm rõ quy trình làm sạch và sắp xếp báo cáo — 15/12/2026

- Đã chỉnh mục 3 của báo cáo: trình bày luồng chuẩn hóa, bổ sung có căn cứ, lọc/cách ly và tiền xử lý; giải thích kilomet thiếu, ví dụ 25 km, quy tắc bổ sung và các giá trị cần kiểm tra. Đã đối chiếu các quy tắc với mã nguồn; không sửa dữ liệu hay huấn luyện lại.
- Mục lục tách thành trang riêng với sáu phần lớn, từng mục riêng, liên kết và số trang sinh tự động. Chuyển kiến trúc và cài đặt xuống phụ lục sau kết luận. Báo cáo hiện có 23 trang; sửa README và số trang kỳ vọng của verify_documents.py.
- Đã biên dịch XeLaTeX hai lượt, xem trực quan trang 3, 6 và 7; mục lục có số trang, tài liệu không vượt giới hạn 25 trang. Chưa chạy verify_documents.py trong lượt này; verification.json phản ánh lần kiểm tra trước và chưa xác nhận PDF mới. Chưa sửa slide, chưa commit/push.

### Bổ sung liên kết Colab và GitHub trong báo cáo — 15/12/2026

- Đã bổ sung cả link notebook Colab và link mã nguồn/dữ liệu GitHub nhánh full-project-data-20261213 tại trang 2 và trang 23 của báo cáo; giữ link riêng tới thư mục kết quả. Sửa tham chiếu trang cứng ở phụ lục thành số trang tự cập nhật và cập nhật README.
- Đã biên dịch XeLaTeX hai lượt; pdfinfo xác nhận báo cáo 23 trang và cả hai URL là hyperlink tại trang 2, 23. Chưa xác minh quyền xem của giảng viên, nội dung notebook trên Drive hoặc sự đồng bộ notebook/Git; chưa chạy verify_documents.py, chưa sửa slide hay push.

### Tách tiêu đề phần lớn và mục — 15/12/2026

- Tách tiêu đề sáu phần I–VI khỏi tiêu đề mục 1, 2, 7, 13, 14, 17 theo góp ý; tên từng phần khớp mục lục. Đã biên dịch XeLaTeX hai lượt và xem trang 4, 11, 17, 18, 21; báo cáo vẫn 23 trang. Không chạy verify_documents.py hoặc sửa slide; báo cáo chưa push.

### Viết rõ phạm vi và giả định — 15/12/2026

- Viết lại hai ý cuối mục 1.2 trang 4: giá rao có thể khác giá giao dịch, thông tin xe chưa thu thập có thể ảnh hưởng giá; một xe có thể có nhiều tin và mã khác nhau nên mã tin chưa đủ xác định trùng xe. Đã biên dịch hai lượt và xem trang 4, báo cáo vẫn 23 trang. Chưa chạy verify_documents.py, chưa sửa slide hoặc push.

### Rà soát và sửa câu chữ toàn báo cáo — 15/12/2026

- Đã rà toàn bộ báo cáo và diễn đạt lại các mục dữ liệu, chia tập, tiền xử lý, thuật toán, thực nghiệm, kết luận và phụ lục; giải thích thuật ngữ cần thiết, làm rõ giá rao/Test lịch sử, mốc cập nhật GD tương đương và phạm vi kiểm tra của sổ theo dõi. Giữ các công thức và số liệu báo cáo.
- Sửa nhãn biểu đồ thành tỷ lệ ô để trống và giải thích ô dung tích trống bao gồm xe điện không áp dụng. Đã dựng lại hình báo cáo bằng build_assets.py từ dữ liệu và dự đoán Validation đã lưu; không huấn luyện lại hay chấm Test.
- Biên dịch XeLaTeX hai lượt, báo cáo 23 trang; xem các trang thay đổi, pdfinfo xác nhận còn link Colab/GitHub. Chưa chạy verify_documents.py; verification.json phản ánh lần kiểm tra trước, slide chưa sửa, thay đổi chưa push.

### Giải thích số cột và chống rò rỉ — 15/12/2026

- Sửa mục 6.3 trang 10: giải thích cột one-hot theo giá trị đủ ngưỡng 50 mẫu Train, OTHER/UNKNOWN, lý do số cột thay đổi và vì sao tham số tiền xử lý chỉ học từ Train, kể cả kiểm định chéo. Đã đối chiếu preprocessing.py, biên dịch XeLaTeX hai lượt, xem trang 10; báo cáo vẫn 23 trang. Không huấn luyện, chưa chạy verify_documents.py hoặc push.

### Làm rõ tài liệu tham khảo Ridge — 15/12/2026

- Viết lại câu ở mục 8.1 trang 12 để [4] được nêu rõ là tài liệu tham khảo về Ridge, không dễ nhầm với trọng số. Biên dịch PDF hai lượt, xem nội dung trang 12, báo cáo vẫn 23 trang; không huấn luyện hay chấm Test, chưa push.

### Tạm dừng chỉnh slide theo mẫu HUST — 15/12/2026

- Theo yêu cầu, đã dừng công việc và lưu mốc này; người dùng có thể nhắn “tiếp tục”. Yêu cầu trước đó là làm slide HUST, rút gọn nội dung, sau đó tìm mẫu trên mạng.
- Đã tìm trang mẫu chính thức https://hust.edu.vn/vi/he-thong-nhan-dien-thuong-hieu/He-thong-NDTH/hust-powerpoint-template.html và tải mẫu đỏ 16:9 từ thư mục Drive trường công bố: ID 15FkcJemHwBEChyv9HnSc-Y51_s_e0qFI. Mẫu tải về là reports/final/HUST_PPT_TEMPLATE_2026_RED_16x9.pptx; đã trích 2 hình nền gốc vào reports/final/hust_template_assets/.
- Đã viết lại reports/final/Group23_Slide.tex thành 11 slide, dùng hình nền từ mẫu chính thức; thêm link Colab, GitHub và kết quả. Giữ kết quả Validation và giới hạn Test độc lập. Đã xuất reports/final/Group23_Slide.pdf 11 trang bằng XeLaTeX; sau lần xem trước đã chỉnh vị trí tiêu đề, bản cuối đã biên dịch nhưng chưa xem lại toàn bộ các trang. Đã sửa lỗi ba bảng không hiển thị ở slide 5–7 trong bản nháp trước; cần kiểm tra lại trên bản cuối.
- Đã cập nhật reports/final/Group23_ThuyetTrinh.md thành 11 slide với thời lượng dự kiến 600 giây; README và verify_documents.py cũng đổi từ 14 thành 11 slide. Chưa chạy verify_documents.py, verification.json vẫn là kết quả kiểm tra cũ; chưa huấn luyện, chấm Test hoặc push.
- Việc cần làm tiếp: đọc mốc và git status; xem trực quan đủ 11 trang PDF sau thay đổi vị trí tiêu đề, kiểm tra link và số trang; đối chiếu lời dẫn với slide và số liệu báo cáo, sửa tràn chữ nếu có. Các ảnh xem tạm reports/final/slide_tmp_*.png, official_tmp_*.png, final_tmp_*.png, thư mục hust_preview_tmp và tệp hust_folder_tmp.html do lượt này tạo có thể dọn sau khi xác định đúng đường dẫn; giữ template PPTX và hust_template_assets. Chưa xác minh quyền xem Colab/GitHub từ tài khoản giảng viên.
