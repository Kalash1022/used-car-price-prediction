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
