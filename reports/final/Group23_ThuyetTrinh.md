# Lời dẫn thuyết trình Nhóm 23

**Đề tài:** Phân tích và dự đoán giá xe ô tô cũ.  
**Slide:** Group23_Slide.pdf, 15 trang.  
**Thời lượng:** 600 giây; phần câu hỏi gợi ý nằm ngoài thời gian trình bày.

| Slide | Nội dung | Thời lượng | Mốc kết thúc |
|---|---|---:|---:|
| 1 | Giới thiệu | 20 giây | 00:20 |
| 2 | Bài toán và đặc điểm dữ liệu | 40 giây | 01:00 |
| 3 | Xử lý dữ liệu | 35 giây | 01:35 |
| 4 | Chia tập và tiền xử lý | 45 giây | 02:20 |
| 5 | Các phương pháp và baseline | 35 giây | 02:55 |
| 6 | Luồng huấn luyện và đánh giá | 45 giây | 03:40 |
| 7 | Linear Regression | 40 giây | 04:20 |
| 8 | Ridge Regression | 40 giây | 05:00 |
| 9 | Decision Tree | 45 giây | 05:45 |
| 10 | Random Forest | 45 giây | 06:30 |
| 11 | KNN | 40 giây | 07:10 |
| 12 | Kết quả trên Validation | 55 giây | 08:05 |
| 13 | Sai số theo nhóm giá | 55 giây | 09:00 |
| 14 | Kết luận và hướng phát triển | 50 giây | 09:50 |
| 15 | Cảm ơn | 10 giây | 10:00 |

## Slide 1 — Giới thiệu

Em chào thầy và các bạn. Nhóm 23 xin trình bày đề tài phân tích và dự đoán giá xe ô tô cũ trong học phần Nhập môn Học máy và khai phá dữ liệu.

## Slide 2 — Bài toán và đặc điểm dữ liệu

Bài toán của nhóm là hồi quy: từ thông tin như hãng, dòng, năm sản xuất, số kilomet, nhiên liệu, hộp số, số chỗ và khu vực, dự đoán giá rao bán của xe cũ từ bốn đến chín chỗ.

Dữ liệu sau lọc gồm 39.431 tin từ Bonbanh, Xe Chợ Tốt và Oto.com.vn. Nhãn là giá người bán đăng, có thể khác giá giao dịch thực tế.

## Slide 3 — Xử lý dữ liệu

Nhóm chuẩn hóa cách viết các trường, lọc theo phạm vi xe cũ bốn đến chín chỗ và cách ly tin mâu thuẫn hoặc nghi trùng. Số chỗ và dung tích được bổ sung khi có căn cứ.

Ví dụ, một quan sát thiếu trường kilomet được điền trung vị học từ Train và thêm dấu hiệu thiếu. Giá trị điền là ước lượng thống kê, không phải số kilomet thực tế được xác minh.

## Slide 4 — Chia tập và tiền xử lý

Tập Train có 32.564 mẫu để học tiền xử lý và mô hình; 4.496 mẫu Validation dùng để chọn cấu hình. Có 2.371 mẫu Test tách lại, được để riêng trong lượt tối ưu mới.

Tập Test này tách từ Validation cũ đã dùng trong quá trình phát triển. Cách chia giữ nguyên Train và tổ chức lại phần Validation lịch sử, nên chưa thể coi Test tách lại là dữ liệu mới hoàn toàn độc lập.

## Slide 5 — Các phương pháp và baseline

Baseline toàn cục dùng trung vị giá của Train. Baseline nhóm dùng trung vị theo hãng và dòng khi có đủ ít nhất 20 mẫu, nếu không thì dùng mức dự phòng theo hãng hoặc toàn bộ Train. Đây là mốc để xem mô hình phức tạp cải thiện đến đâu.

Nhóm còn thử Linear Regression, Ridge, Decision Tree, Random Forest và KNN, được tự cài thuật toán cốt lõi bằng Python và NumPy.

## Slide 6 — Luồng huấn luyện và đánh giá

Dữ liệu sau làm sạch được chia thành các tập. Bộ tiền xử lý học trung vị, chuẩn hóa và danh mục từ Train rồi biến đổi Train và Validation.

Từ Train, mỗi phương pháp tạo mô hình hoặc lưu dữ liệu. Riêng KNN lưu các xe Train để tìm xe gần nhất khi dự đoán. Nhóm dự đoán Validation, tính MAE, RMSE và R² rồi chọn cấu hình. Bước đánh giá cuối cần dữ liệu Test mới độc lập sau khi chốt cấu hình.

## Slide 7 — Linear Regression

Linear Regression dự đoán từ tổng có trọng số của đặc trưng. Nhóm học trọng số bằng Batch Gradient Descent trên Train để giảm sai số bình phương.

Trong thử nghiệm log giá, mô hình học log của giá rồi đổi ngược kết quả về giá để đánh giá. Cấu hình không Ridge đạt MAE Validation 154,283 triệu đồng.

## Slide 8 — Ridge Regression

Ridge dùng cùng mô hình tuyến tính nhưng thêm thành phần phạt độ lớn trọng số. Hệ số lambda quyết định mức phạt; hệ số chặn không bị phạt.

Điều chuẩn cho phép khảo sát tác động khi đặc trưng tương quan. Cấu hình log giá với lambda bằng mười mũ trừ năm đạt MAE 154,354 triệu đồng trên Validation. Hai kết quả log rất gần nhau trên tập này.

## Slide 9 — Decision Tree

Cây hồi quy chia các mẫu theo đặc trưng và ngưỡng làm giảm sai số bình phương. Mẫu đi đến một lá sẽ nhận giá dự đoán bằng trung bình các mẫu Train tại lá đó.

Cấu hình đã chọn có độ sâu tối đa 55, ít nhất hai mẫu mỗi lá và ngưỡng giảm sai số 100. MAE Validation là 107,381 triệu đồng.

## Slide 10 — Random Forest

Random Forest kết hợp nhiều cây. Mỗi cây dùng mẫu bootstrap và tập đặc trưng ngẫu nhiên tại nút; giá dự đoán là trung bình dự đoán của các cây.

Cấu hình có MAE thấp nhất trong các lượt hoàn tất dùng 51 cây, sâu tối đa 60 và xét 50% đặc trưng tại mỗi nút. MAE trên Validation là 93,414 triệu đồng.

## Slide 11 — KNN

KNN tìm các xe Train gần nhất theo khoảng cách trên các đặc trưng sau tiền xử lý rồi tính trung bình giá có trọng số. Cấu hình được chọn có năm xe lân cận và trọng số một chia khoảng cách.

Trên Validation, cấu hình này đạt MAE 110,120 triệu đồng. Nếu có các mẫu khoảng cách bằng không, chương trình dùng trung bình giá của những mẫu đó.

## Slide 12 — Kết quả trên Validation

Biểu đồ so sánh MAE của hai baseline và các cấu hình mô hình trên cùng 4.496 mẫu Validation. Ví dụ, baseline nhóm đạt 263,319 triệu, Linear log đạt 154,283 triệu, Decision Tree đạt 107,381 triệu và Forest đạt 93,414 triệu.

MAE là sai số tuyệt đối trung bình. Validation đã được dùng nhiều lần để chọn cấu hình, nên thứ hạng và sai số cần được kiểm tra lại trên dữ liệu mới.

## Slide 13 — Sai số theo nhóm giá

Bảng màu trình bày MAE của tất cả cấu hình theo ba nhóm giá rao. Màu đậm hơn là MAE lớn hơn, đơn vị triệu đồng; số lượng mẫu được ghi bên dưới từng nhóm.

Với Forest, MAE lần lượt khoảng 38,1 triệu ở nhóm dưới 500 triệu, 62,0 triệu ở nhóm 500 triệu đến dưới một tỷ, và 294,8 triệu ở nhóm từ một tỷ. Đây là sai số tuyệt đối, không trực tiếp cho biết tỷ lệ sai số; giá rao chỉ được dùng để phân tích sau dự đoán.

## Slide 14 — Kết luận và hướng phát triển

Nhóm đã tự cài và so sánh các phương pháp hồi quy. Trong những cấu hình đã thử, Forest có MAE thấp nhất trên Validation; KNN trọng số có RMSE thấp hơn Forest.

Nhóm sẽ tiếp tục rà soát dữ liệu bất thường và tin trùng, bổ sung thông tin xe, đánh giá bằng Test mới độc lập và hoàn thiện mô hình cùng notebook. Liên kết Colab, GitHub và kết quả thực nghiệm nằm cuối slide.

## Slide 15 — Cảm ơn

Phần trình bày xin kết thúc. Em cảm ơn thầy và các bạn.

## Câu hỏi có thể gặp

**Vì sao tập Test tách lại chưa độc lập dù có nhiều dữ liệu?**  
Tập này lấy từ Validation cũ từng tham gia quá trình phát triển, trong khi Train được giữ nguyên. Số lượng mẫu lớn không tự xóa ảnh hưởng của việc đã sử dụng dữ liệu đó để ra quyết định. Cần chốt cấu hình rồi đánh giá thêm bằng dữ liệu mới không trùng nhóm tin.

**Vì sao hồi quy lại dùng Decision Tree?**  
CART có phiên bản hồi quy, chọn phép chia làm giảm sai số bình phương và dự đoán giá trung bình ở lá.

**Vì sao Forest tốt hơn theo MAE nhưng KNN có RMSE thấp hơn?**  
MAE đo sai số tuyệt đối trung bình; RMSE nhạy hơn với một số sai số rất lớn. Hai chỉ số có thể cho thứ hạng khác nhau.

**Số kilomet bị thiếu được xử lý thế nào?**  
Bộ tiền xử lý điền trung vị tính từ Train và thêm một biến cho biết giá trị ban đầu bị thiếu. Đây là ước lượng, không phải số đo được xác minh.
