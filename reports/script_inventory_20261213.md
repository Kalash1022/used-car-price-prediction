# Phân loại mã nguồn và script dự án

Rà soát ngày 13/12/2026. Phạm vi kiểm kê chi tiết: các file Python trực tiếp trong `scripts/`; đồng thời đối chiếu các package chính, README và import tĩnh. Danh sách này phản ánh mã hiện có, không chứng minh mọi lệnh còn chạy được với dữ liệu và môi trường bất kỳ.

## Mã mô hình và luồng chính

| Phần | Đường dẫn | Vai trò |
| --- | --- | --- |
| Baseline | [baseline/model.py](../car_price_ml/models/baseline/model.py) | Dự đoán theo trung vị giá, gồm baseline toàn bộ và theo nhóm. |
| Hồi quy tuyến tính | [linear/model.py](../car_price_ml/models/linear/model.py), [ordinary/model.py](../car_price_ml/models/linear/ordinary/model.py), [ridge/model.py](../car_price_ml/models/linear/ridge/model.py) | Bộ giải và gradient dùng chung; hai lớp cấu hình hồi quy không Ridge và có Ridge. |
| KNN | [knn/model.py](../car_price_ml/models/knn/model.py) | Thuật toán KNN hồi quy. |
| Decision Tree | [tree/model.py](../car_price_ml/models/tree/model.py) | Cây quyết định hồi quy. |
| Random Forest | [forest/model.py](../car_price_ml/models/forest/model.py) | Rừng ngẫu nhiên; sử dụng lớp Decision Tree. |
| Tiền xử lý, chia tập | [preprocessing.py](../car_price_ml/preprocessing.py), [splitting.py](../car_price_ml/splitting.py) | Chuyển dữ liệu thành đặc trưng và chia tập theo nhóm. |
| Huấn luyện, đánh giá, dự đoán | [training.py](../car_price_ml/training.py), [evaluation.py](../car_price_ml/evaluation.py), [prediction.py](../car_price_ml/prediction.py), [main.py](../car_price_ml/main.py) | Thực hiện quy trình và cung cấp các lệnh của `car_price_ml`. |
| Lưu và nạp | [serialization.py](../car_price_ml/models/serialization.py), [artifacts.py](../car_price_ml/artifacts.py) | Chuyển model sang/từ artifact và ghi kết quả. |
| Crawler và chuẩn hóa | [car_crawler/](../car_crawler/) | Thu thập và chuẩn hóa nguồn; pipeline ML hiện import trực tiếp `car_crawler.pipelines.normalizer` và `csv_writer`, nên không thể coi toàn bộ package này là độc lập với ML. |

Phân biệt: `car_price_ml/models/` chứa thuật toán; `car_price_ml/` chứa pipeline ML; `scripts/` chủ yếu là lệnh phục vụ dữ liệu, thực nghiệm, báo cáo và notebook. `tests/` kiểm tra phần mềm; `reports/`, `data/`, `experiments/` và `saved_models/` chứa kết quả/dữ liệu/artifact chứ không phải thuật toán.

## Kiểm kê thư mục scripts/

Tổng cộng **76 file Python**: đã gỡ script thông báo Windows, sau đó thêm wrapper khôi phục lượt quét. Phân loại theo mục đích chính; một file có thể phục vụ nhiều việc.

### 1. Lượt quét Random Forest vừa hoàn tất và phụ thuộc (8 file)

Liên quan trực tiếp tới thực nghiệm Random Forest và việc theo dõi; không phải mã định nghĩa thuật toán. Lượt quét đã dừng sau depth 56; giữ các file nếu cần tái tạo hoặc tiếp tục từ checkpoint.

- [compare_tree_forest_configs_20261213.py](../scripts/compare_tree_forest_configs_20261213.py)
- [continue_forest_grid_20261213.py](../scripts/continue_forest_grid_20261213.py)
- [report_forest_exact_depths_20261213.py](../scripts/report_forest_exact_depths_20261213.py)
- [resume_forest_exact_robust_20261213.py](../scripts/resume_forest_exact_robust_20261213.py)
- [sweep_forest_100_20261213.py](../scripts/sweep_forest_100_20261213.py)
- [sweep_forest_exact_depths_20261213.py](../scripts/sweep_forest_exact_depths_20261213.py)
- [sweep_forest_low_depths_20261213.py](../scripts/sweep_forest_low_depths_20261213.py)
- [watch_forest_exact_depths_20261213.py](../scripts/watch_forest_exact_depths_20261213.py)

### 2. Thí nghiệm, đánh giá và lưu mô hình (43 file)

Dùng để chạy lại các thí nghiệm Linear, KNN, Decision Tree và Random Forest, xuất đánh giá hoặc lưu mô hình được chọn. Các file này liên quan tới mô hình, nhưng không phải nơi chứa định nghĩa thuật toán chính.

- [compare_knn_k_20261212.py](../scripts/compare_knn_k_20261212.py)
- [compare_knn_large_k_20261213.py](../scripts/compare_knn_large_k_20261213.py)
- [compare_knn_more_k_20261212.py](../scripts/compare_knn_more_k_20261212.py)
- [compare_knn_step1_20261213.py](../scripts/compare_knn_step1_20261213.py)
- [compare_tree_14_16_17_18_20261212.py](../scripts/compare_tree_14_16_17_18_20261212.py)
- [compare_tree_depths_20261212.py](../scripts/compare_tree_depths_20261212.py)
- [compare_tree_odd_depths_20261212.py](../scripts/compare_tree_odd_depths_20261212.py)
- [compare_tree_step1_20261212.py](../scripts/compare_tree_step1_20261212.py)
- [compare_tree_step1_31_45_20261212.py](../scripts/compare_tree_step1_31_45_20261212.py)
- [compare_tree_step1_46_60_20261212.py](../scripts/compare_tree_step1_46_60_20261212.py)
- [continue_forest_20261213.py](../scripts/continue_forest_20261213.py)
- [converge_linear_models_20261213.py](../scripts/converge_linear_models_20261213.py)
- [evaluate_current_validation_20261212.py](../scripts/evaluate_current_validation_20261212.py)
- [extend_forest_21_20261213.py](../scripts/extend_forest_21_20261213.py)
- [extra_tree_configs_20261213.py](../scripts/extra_tree_configs_20261213.py)
- [optimize_trees_20261213.py](../scripts/optimize_trees_20261213.py)
- [report_all_samples.py](../scripts/report_all_samples.py)
- [report_holdout.py](../scripts/report_holdout.py)
- [report_knn_validation_20261212.py](../scripts/report_knn_validation_20261212.py)
- [run_linear_20261212.py](../scripts/run_linear_20261212.py)
- [save_selected_forest_20261213.py](../scripts/save_selected_forest_20261213.py)
- [save_selected_tree_20261213.py](../scripts/save_selected_tree_20261213.py)
- [save_weighted_knn_20261213.py](../scripts/save_weighted_knn_20261213.py)
- [sweep_forest_depth100_20261213.py](../scripts/sweep_forest_depth100_20261213.py)
- [sweep_forest_depth80_20261213.py](../scripts/sweep_forest_depth80_20261213.py)
- [sweep_pruned_forest_depths_20261213.py](../scripts/sweep_pruned_forest_depths_20261213.py)
- [sweep_tree_depth_100_20261213.py](../scripts/sweep_tree_depth_100_20261213.py)
- [sweep_tree_gain100_depth_100_20261213.py](../scripts/sweep_tree_gain100_depth_100_20261213.py)
- [sweep_tree_leaf1_gain0_depth_100_20261213.py](../scripts/sweep_tree_leaf1_gain0_depth_100_20261213.py)
- [train_knn_20261212.py](../scripts/train_knn_20261212.py)
- [train_linear_models_20261213.py](../scripts/train_linear_models_20261213.py)
- [tune_forest_features_20261213.py](../scripts/tune_forest_features_20261213.py)
- [tune_knn_weighted_20261213.py](../scripts/tune_knn_weighted_20261213.py)
- [tune_linear_12000_20261212.py](../scripts/tune_linear_12000_20261212.py)
- [tune_linear_20261212.py](../scripts/tune_linear_20261212.py)
- [tune_linear_more_20261212.py](../scripts/tune_linear_more_20261212.py)
- [tune_linear_rates_20261212.py](../scripts/tune_linear_rates_20261212.py)
- [tune_log_linear_convergence_20261213.py](../scripts/tune_log_linear_convergence_20261213.py)
- [tune_tree_stopping_20261213.py](../scripts/tune_tree_stopping_20261213.py)
- [verify_forest_depth100_20261213.py](../scripts/verify_forest_depth100_20261213.py)
- [verify_forest_depth80_20261213.py](../scripts/verify_forest_depth80_20261213.py)
- [verify_selected_100_20261213.py](../scripts/verify_selected_100_20261213.py)
- [visual_prediction_examples_20261211.py](../scripts/visual_prediction_examples_20261211.py)

### 3. Chuẩn bị, kiểm tra và xuất dữ liệu (19 file)

Liên quan gián tiếp tới mô hình qua dữ liệu, chia tập và truy vết. Một số gắn với nguồn hoặc dataset cụ thể; chưa thể coi là không cần thiết nếu muốn tái tạo dữ liệu và kết quả.

- [audit_data_available_20261212.py](../scripts/audit_data_available_20261212.py)
- [audit_data_available_excluded_20261212.py](../scripts/audit_data_available_excluded_20261212.py)
- [audit_development_data_20261211.py](../scripts/audit_development_data_20261211.py)
- [audit_missing_seats_20261212.py](../scripts/audit_missing_seats_20261212.py)
- [audit_seat_source_hints_20261212.py](../scripts/audit_seat_source_hints_20261212.py)
- [build_chotot_supplements.py](../scripts/build_chotot_supplements.py)
- [build_retrospective_split_20261211.py](../scripts/build_retrospective_split_20261211.py)
- [clean_development_20261211.py](../scripts/clean_development_20261211.py)
- [enrich_engine_references_20261211.py](../scripts/enrich_engine_references_20261211.py)
- [export_mileage_median_20261211.py](../scripts/export_mileage_median_20261211.py)
- [export_progress_datasets.py](../scripts/export_progress_datasets.py)
- [export_split_csv.py](../scripts/export_split_csv.py)
- [import_chotot_data.py](../scripts/import_chotot_data.py)
- [inventory_chotot_evidence.py](../scripts/inventory_chotot_evidence.py)
- [prepare_chotot_training.py](../scripts/prepare_chotot_training.py)
- [prepare_data_20261211.py](../scripts/prepare_data_20261211.py)
- [report_chotot_training.py](../scripts/report_chotot_training.py)
- [reserve_missing_seats_20261212.py](../scripts/reserve_missing_seats_20261212.py)
- [summarize_missing_seats_20261212.py](../scripts/summarize_missing_seats_20261212.py)

### 4. Colab, demo và hỗ trợ package (6 file)

Phục vụ tạo notebook, làm việc trên Colab hoặc khôi phục model demo; không cài đặt thuật toán. README hiện hướng dẫn dùng một số file trong nhóm này.

- [__init__.py](../scripts/__init__.py)
- [colab_workspace.py](../scripts/colab_workspace.py)
- [export_colab_demo.py](../scripts/export_colab_demo.py)
- [export_team_colab.py](../scripts/export_team_colab.py)
- [export_visual_colab.py](../scripts/export_visual_colab.py)
- [restore_demo_model.py](../scripts/restore_demo_model.py)

## Phụ thuộc cần lưu ý

- `continue_forest_grid_20261213.py` đã được cấu hình dừng sau depth 56; không tự gọi `sweep_forest_low_depths_20261213.py`. `resume_forest_exact_robust_20261213.py` import sweep gốc; script sweep gốc và script độ sâu thấp import hàm từ `sweep_forest_100_20261213.py`, file này lại import cấu hình từ `compare_tree_forest_configs_20261213.py`.
- `watch_forest_exact_depths_20261213.py` import `report_forest_exact_depths_20261213.py` để cập nhật bảng báo cáo; script thông báo Windows đã được gỡ theo yêu cầu.
- Các script thực nghiệm khác cũng có phụ thuộc chéo, ví dụ nhóm so sánh KNN dùng `train_knn_20261212.py`; nhóm chia dữ liệu dùng `export_split_csv.py`; các bộ xuất Colab import lẫn nhau.
- `scripts.restore_demo_model` được README dùng để khôi phục model demo; các script import dữ liệu Chợ Tốt và xuất split cũng được README nhắc đến.
- Những lượt thử có thể kiểm tra hash mã nguồn, đường dẫn, split và artifact để tiếp tục hoặc tái tạo. Chuyển, đổi tên, sửa hoặc xóa file có thể làm lệnh hoặc quá trình resume thất bại, kể cả khi script không phải thuật toán chính.
- Rà soát này chưa chứng minh script lịch sử nào an toàn để xóa. Chưa di chuyển hoặc xóa file.

## File JSON đang mở trong `reports/`

`predictions/depth_058/tree_002.json` là metadata của dự đoán validation cho cây số 2, chứa depth, index, seed và SHA-256 của file dự đoán. Đây không phải script hay cấu trúc đầy đủ của cây. File `.npy` đi kèm chứa dự đoán; cả hai hỗ trợ kiểm tra và tiếp tục thực nghiệm, không tự chạy khi dùng lệnh dự đoán model thông thường.

