# Rà soát người bán và ứng viên xe đăng lại

Dataset: `used-cars-v1-93934f6496a9f9a6`; ledger: `usage-a06cb1c1c6038f57`.

```json
{
  "samples": 647,
  "source_status": {
    "matches": 647
  },
  "seller_status": {
    "confirmed": 461,
    "unknown_no_evidence": 186
  },
  "samples_with_uploader_key": 647,
  "samples_with_car_photos": 647,
  "duplicate_candidate_pairs": 2,
  "candidate_groups": 4,
  "candidate_pairs_crossing_development_test": 1,
  "ignored_nonspecific_photo_urls": 0,
  "automatically_merged_groups": 0,
  "mileage_flags_still_requiring_actual_verification": 50
}
```

| Tin trái | Tin phải | Bằng chứng | Qua development/Test |
| --- | --- | --- | --- |
| 7067177 | 7066310 | same_uploader_specs_and_positive_mileage | True |
| 7027733 | 7028153 | same_uploader_specs_and_positive_mileage | False |

Mỗi cặp chỉ là ứng viên cần rà soát; chưa xác nhận là cùng xe và chưa gộp nhóm.
URL ảnh giống nhau chỉ chứng minh có dùng lại đường dẫn; chưa tải/so sánh nội dung ảnh. Không tìm được cặp cũng không chứng minh không trùng xe.
Uploader key băm từ tài khoản trong đường dẫn ảnh; không suy ra người bán là cá nhân hay salon từ key hoặc việc thiếu link salon.
Chỉ đối chiếu HTML có URL/ID/thời điểm khớp; giữ thiếu seller_type khi không có bằng chứng.
Không dùng giá hoặc sai số để tìm cặp. Kilomet thực tế vẫn chưa được xác minh; giữ nguyên số 0 và số nhỏ.
check-usage --review-id có thể giữ ngoài development các ứng viên nối với nhóm Test; đây là cách ly để rà soát, không phải gộp xe.
