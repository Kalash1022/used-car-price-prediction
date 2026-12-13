# Random Forest: ưu tiên độ sâu 56–62, số cây 1–100

Cập nhật 2026-12-13 23:17:12 +0700; hoàn tất 7/7 độ sâu trong vùng ưu tiên; 46/100 độ sâu trong toàn bộ bảng; trạng thái: `complete_narrowed`.

Tốt nhất tạm thời: depth 60, 51 cây, MAE 93.414337 triệu đồng.

- Train: 32.564 mẫu; validation: 4.496 mẫu; seed 42; max_features 0,5; min_samples_leaf 2; min_samples_split 2; gain 0.
- Mỗi độ sâu dùng một rừng có 100 cây theo cùng seed; điểm được tính từ tiền tố 1–100 và trình bày giảm dần 100–1, tương đương các rừng có số cây tương ứng.
- Depth 100 và 49 dùng kết quả đã lưu; sweep 50–99 chỉ tái sử dụng cây khi giới hạn độ sâu không thay đổi cây. Theo lựa chọn của người dùng, dừng sau depth 56; depth 49 được giữ làm đối chứng.
- Các điểm validation đã được dùng nhiều lần để lựa chọn; chưa đánh giá Test. Kết quả hiện tại không phải ước lượng độc lập.
- Dự đoán từng cây được lưu để tiếp tục; không phải tất cả model cây được lưu.

| Độ sâu | Trạng thái | Số cây tốt nhất | MAE validation (triệu đồng) |
| ---: | --- | ---: | ---: |
| 100 | Xong | 98 | 93.925777 |
| 99 | Xong | 98 | 93.925777 |
| 98 | Xong | 98 | 93.925777 |
| 97 | Xong | 98 | 93.925777 |
| 96 | Xong | 98 | 93.925777 |
| 95 | Xong | 98 | 93.925777 |
| 94 | Xong | 98 | 93.925777 |
| 93 | Xong | 98 | 93.925777 |
| 92 | Xong | 98 | 93.925777 |
| 91 | Xong | 98 | 93.925777 |
| 90 | Xong | 98 | 93.925777 |
| 89 | Xong | 98 | 93.925777 |
| 88 | Xong | 98 | 93.925777 |
| 87 | Xong | 98 | 93.925777 |
| 86 | Xong | 98 | 93.925777 |
| 85 | Xong | 98 | 93.925777 |
| 84 | Xong | 98 | 93.942828 |
| 83 | Xong | 98 | 93.877574 |
| 82 | Xong | 98 | 93.909651 |
| 81 | Xong | 98 | 93.915784 |
| 80 | Xong | 98 | 93.960054 |
| 79 | Xong | 98 | 93.990194 |
| 78 | Xong | 98 | 93.955802 |
| 77 | Xong | 98 | 94.076478 |
| 76 | Xong | 100 | 94.247477 |
| 75 | Xong | 100 | 94.224416 |
| 74 | Xong | 98 | 94.057683 |
| 73 | Xong | 98 | 94.216664 |
| 72 | Xong | 100 | 94.229473 |
| 71 | Xong | 100 | 94.332797 |
| 70 | Xong | 100 | 94.271445 |
| 69 | Xong | 98 | 93.942519 |
| 68 | Xong | 100 | 94.377299 |
| 67 | Xong | 98 | 93.964644 |
| 66 | Xong | 100 | 94.528806 |
| 65 | Xong | 100 | 94.390548 |
| 64 | Xong | 100 | 95.164242 |
| 63 | Xong | 51 | 94.419746 |
| 62 | Xong | 51 | 93.727306 |
| 61 | Xong | 61 | 95.265676 |
| 60 | Xong | 51 | 93.414337 |
| 59 | Xong | 90 | 94.925705 |
| 58 | Xong | 98 | 94.397486 |
| 57 | Xong | 87 | 94.387148 |
| 56 | Xong | 87 | 95.450311 |
| 55 | Chưa xong | — | — |
| 54 | Chưa xong | — | — |
| 53 | Chưa xong | — | — |
| 52 | Chưa xong | — | — |
| 51 | Chưa xong | — | — |
| 50 | Chưa xong | — | — |
| 49 | Xong | 74 | 93.769840 |
| 48 | Chưa xong | — | — |
| 47 | Chưa xong | — | — |
| 46 | Chưa xong | — | — |
| 45 | Chưa xong | — | — |
| 44 | Chưa xong | — | — |
| 43 | Chưa xong | — | — |
| 42 | Chưa xong | — | — |
| 41 | Chưa xong | — | — |
| 40 | Chưa xong | — | — |
| 39 | Chưa xong | — | — |
| 38 | Chưa xong | — | — |
| 37 | Chưa xong | — | — |
| 36 | Chưa xong | — | — |
| 35 | Chưa xong | — | — |
| 34 | Chưa xong | — | — |
| 33 | Chưa xong | — | — |
| 32 | Chưa xong | — | — |
| 31 | Chưa xong | — | — |
| 30 | Chưa xong | — | — |
| 29 | Chưa xong | — | — |
| 28 | Chưa xong | — | — |
| 27 | Chưa xong | — | — |
| 26 | Chưa xong | — | — |
| 25 | Chưa xong | — | — |
| 24 | Chưa xong | — | — |
| 23 | Chưa xong | — | — |
| 22 | Chưa xong | — | — |
| 21 | Chưa xong | — | — |
| 20 | Chưa xong | — | — |
| 19 | Chưa xong | — | — |
| 18 | Chưa xong | — | — |
| 17 | Chưa xong | — | — |
| 16 | Chưa xong | — | — |
| 15 | Chưa xong | — | — |
| 14 | Chưa xong | — | — |
| 13 | Chưa xong | — | — |
| 12 | Chưa xong | — | — |
| 11 | Chưa xong | — | — |
| 10 | Chưa xong | — | — |
| 9 | Chưa xong | — | — |
| 8 | Chưa xong | — | — |
| 7 | Chưa xong | — | — |
| 6 | Chưa xong | — | — |
| 5 | Chưa xong | — | — |
| 4 | Chưa xong | — | — |
| 3 | Chưa xong | — | — |
| 2 | Chưa xong | — | — |
| 1 | Chưa xong | — | — |

Bảng 10.000 cấu hình: `grid_scores.csv`; dòng pending chưa có kết quả, bao gồm depth 1–55 ngoài phạm vi ưu tiên (ngoại trừ depth 49 đã có kết quả).
Trạng thái chạy nền: `queue_progress.json`; tiến độ theo cây trong các thư mục quét tương ứng.
