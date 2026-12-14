# Lời dẫn thuyết trình Nhóm 23

**Đề tài:** Phân tích và dự đoán giá xe ô tô cũ.  
**Tài liệu trình chiếu:** `Group23_Slide.pdf`, 14 slide.  
**Thời lượng:** 10 phút, tính cả chuyển slide và dừng để chỉ biểu đồ. Phần hỏi đáp cuối tài liệu nằm ngoài 10 phút.

Các đoạn dưới đây là lời dẫn để tập trình bày. Không cần đọc nguyên tên file, đường dẫn hoặc toàn bộ công thức trên slide. Không chạy huấn luyện hay chấm Test trong lúc thuyết trình; slide demo giới thiệu lệnh dự đoán với artifact đã lưu.

| Slide | Nội dung trên slide | Thời lượng | Mốc kết thúc |
|---|---|---:|---:|
| 1 | Trang mở đầu | 25 giây | 00:25 |
| 2 | Bài toán và phạm vi | 35 giây | 01:00 |
| 3 | Dữ liệu đa nguồn | 40 giây | 01:40 |
| 4 | Làm sạch và giới hạn | 45 giây | 02:25 |
| 5 | Chia tập | 45 giây | 03:10 |
| 6 | Tiền xử lý | 40 giây | 03:50 |
| 7 | Thuật toán và công thức | 55 giây | 04:45 |
| 8 | Thiết kế thực nghiệm | 35 giây | 05:20 |
| 9 | So sánh kết quả | 60 giây | 06:20 |
| 10 | Độ sâu và số cây | 45 giây | 07:05 |
| 11 | KNN và Linear | 45 giây | 07:50 |
| 12 | Phân tích sai số | 45 giây | 08:35 |
| 13 | Demo và liên kết | 35 giây | 09:10 |
| 14 | Kết quả và bước tiếp theo | 50 giây | 10:00 |

## Slide 1 — Trang mở đầu

**00:00–00:25 · 25 giây**

Em chào thầy và các bạn. Nhóm 23 xin trình bày đề tài “Phân tích và dự đoán giá xe ô tô cũ”. Nhóm xây dựng quy trình từ thu thập, xử lý dữ liệu đến huấn luyện và dự đoán. Điểm tập trung của bài là tự cài các thuật toán bằng Python và NumPy, sau đó so sánh trên cùng dữ liệu. Phần trình bày gồm dữ liệu, phương pháp, kết quả và các giới hạn hiện tại.

*[Chuyển slide tại mốc 00:25.]*

## Slide 2 — Dự đoán giá rao bán xe cũ 4–9 chỗ

**00:25–01:00 · 35 giây**

Đây là bài toán hồi quy có giám sát. Đầu vào là hãng, dòng xe, phiên bản, tuổi xe, kilomet đã chạy, các thông số kỹ thuật và khu vực. Đầu ra là một giá trị liên tục bằng đồng Việt Nam.

Nhóm giới hạn xe đã qua sử dụng từ bốn đến chín chỗ. Nhãn lấy từ tin đăng nên kết quả dự đoán là **giá rao bán**; nhóm chưa có dữ liệu giá giao dịch. MAE là tiêu chí chính để chọn cấu hình, còn RMSE và R bình phương giúp nhìn thêm mức độ sai số và ảnh hưởng của các trường hợp lệch lớn.

## Slide 3 — Dữ liệu đa nguồn, có phiên bản và truy vết

**01:00–01:40 · 40 giây**

Phiên bản dữ liệu dùng trong các thực nghiệm hiện tại giữ lại 39.431 tin từ ba nguồn: Bonbanh, Chợ Tốt và Oto. Số lượng từng nguồn được thể hiện trên biểu đồ; Bonbanh và Chợ Tốt chiếm phần lớn. Có thêm 1.564 tin bị loại hoặc cách ly theo chính sách xử lý.

Nhóm giữ dữ liệu gốc, thời điểm quan sát, snapshot, manifest và hash để truy vết phiên bản. Nhờ vậy có thể đối chiếu một tin được giữ hay bị loại vì lý do nào. Giá trung vị của tập là khoảng 489 triệu đồng, nhưng phân bố có phần đuôi dài, nên không thể chỉ nhìn giá trung bình để mô tả toàn bộ dữ liệu.

*[Chỉ ba nguồn và phần ghi chú lưu trữ; không đọc dataset ID.]*

## Slide 4 — Làm sạch có căn cứ; dữ liệu vẫn còn giới hạn

**01:40–02:25 · 45 giây**

Nhóm lọc đúng phạm vi, chuẩn hóa tên danh mục và cách ly những tin có dấu hiệu xung đột giá, năm, số chỗ hoặc nghi trùng giữa các tập. Hai mươi lăm giá trị dung tích được bổ sung từ tài liệu tham chiếu và lưu bằng chứng; đây chưa phải xác minh từng xe bằng số VIN.

Kilomet mâu thuẫn hoặc bằng không chưa xác minh được chuyển thành thiếu trong đầu vào, đồng thời giữ giá trị gốc và cờ. Tuy nhiên, dữ liệu vẫn thiếu khoảng 13% kilomet và 45% phiên bản. Có 90 cờ kilomet cao, với cực đại 97,68 triệu kilomet; nhóm chưa loại hay che các giá trị này khỏi mô hình. Giá cực đại 66 tỷ cũng cần đối chiếu nguồn. Vì vậy, nhóm xem làm sạch là một quy trình còn phải tiếp tục.

## Slide 5 — Chia tập và bảo vệ dữ liệu đánh giá

**02:25–03:10 · 45 giây**

Phân vai hiện tại gồm 32.564 mẫu Train, 4.496 mẫu Validation và 2.371 mẫu Test hồi cứu. Train dùng để học tiền xử lý và tham số mô hình. Validation dùng để chọn cấu hình, còn Test hồi cứu không được chấm trong các lượt tối ưu mới này.

Nhóm lưu danh sách chia tập và lịch sử sử dụng, giữ nhóm tin trong cùng một tập. Tỷ lệ trên slide kế thừa quá trình phát triển dữ liệu, không phải một lần chia mới theo tỷ lệ 70–15–15.

Giới hạn quan trọng là Validation đã dùng nhiều lần, còn Test hồi cứu có lịch sử tham gia phát triển dữ liệu. Do đó, các kết quả trình bày sau đây là kết quả trên Validation. Nhóm cần thu thập Test độc lập mới sau khi chốt cấu hình để đánh giá khả năng tổng quát.

## Slide 6 — Tiền xử lý chỉ học từ Train

**03:10–03:50 · 40 giây**

Năm biến số là tuổi, kilomet, kilomet mỗi năm, dung tích và số chỗ; mỗi biến có thêm cờ thiếu. Tuổi xe lấy năm quan sát theo UTC cộng bảy trừ năm sản xuất. Mẫu thiếu kilomet được điền trung vị toàn Train là 62.000 kilomet; đây là giá trị thống kê, không phải số đo thực tế của chiếc xe.

Sau đó nhóm chuẩn hóa số bằng trung bình và độ lệch chuẩn Train, đồng thời one-hot mười trường phân loại. Trong thực nghiệm này, danh mục dưới **50 mẫu Train** được xếp vào nhóm hiếm; thiếu và chưa gặp được mã hóa riêng. Tổng đầu vào là 359 đặc trưng. Validation và xe mới dùng lại toàn bộ trạng thái này, không học lại từ đầu vào dự đoán.

## Slide 7 — Các thuật toán tự cài và công thức cốt lõi

**03:50–04:45 · 55 giây**

Nhóm dùng hai baseline trung vị làm mốc. Baseline nhóm lấy trung vị theo hãng và dòng khi đủ hai mươi mẫu; nếu không đủ thì lùi về hãng, rồi toàn Train.

Hồi quy tuyến tính dự đoán bằng tổng các đặc trưng nhân trọng số cộng hệ số chặn. Hàm mất mát là MSE; Ridge thêm phần phạt bình phương trọng số, không phạt hệ số chặn. Các tham số được học bằng Batch Gradient Descent.

Cây CART tìm phép chia làm giảm tổng bình phương sai số, và mỗi lá trả trung bình giá của các mẫu Train trong lá. Vì đầu ra của lá là số liên tục nên cây ở đây dùng cho hồi quy.

Random Forest huấn luyện nhiều cây với bootstrap và đặc trưng ngẫu nhiên, rồi lấy trung bình dự đoán. KNN tìm các xe gần nhất theo khoảng cách Euclid; phiên bản trọng số ưu tiên các xe gần hơn. Phần thuật toán này đều được tự cài bằng Python và NumPy.

## Slide 8 — Thực nghiệm cùng dữ liệu và cùng tiêu chí

**04:45–05:20 · 35 giây**

Để so sánh, nhóm giữ cố định Train, Validation và tiền xử lý học từ Train. KNN được thử k từ một đến một trăm cho trung bình đều, và từ một đến hai mươi cho hai kiểu trọng số khoảng cách.

Với cây và rừng, nhóm thay đổi độ sâu, số mẫu lá, số cây và các điều kiện chia. Lượt quét rừng hiện có 46 độ sâu hoàn chỉnh, mỗi độ sâu đánh giá một đến một trăm cây, tổng cộng 4.600 cấu hình. Đây chưa phải toàn bộ mười nghìn tổ hợp. Linear và Ridge được kiểm tra hội tụ bằng chuẩn gradient. Mỗi kết quả đều lưu cấu hình và dự đoán để đối chiếu.

## Slide 9 — Forest có MAE thấp nhất trong cấu hình đã thử

**05:20–06:20 · 60 giây**

Biểu đồ so sánh trên cùng 4.496 mẫu Validation. Random Forest có MAE thấp nhất hiện tìm được, khoảng **93,41 triệu đồng**. Cây quyết định đạt khoảng 107,38 triệu, KNN trọng số khoảng 110,12 triệu, còn hai mô hình tuyến tính dùng log giá khoảng 154 triệu.

So với baseline trung vị nhóm, Forest giảm MAE khoảng **64,52%** trên đúng tập này. Con số đó thể hiện mức giảm sai số tuyệt đối trung bình; không có nghĩa giá của mỗi xe đều được dự đoán chính xác thêm 64%.

Nếu nhìn RMSE, Forest là khoảng 751,16 triệu, còn KNN được chọn là 706,06 triệu. Điều này cho thấy thứ hạng còn phụ thuộc tiêu chí: cấu hình có MAE thấp hơn vẫn có thể chịu một số sai số rất lớn. Nhóm chọn theo MAE đã xác định trước, đồng thời báo cáo RMSE để tránh che khuất phần đuôi sai số.

Cuối cùng, đây là các cấu hình được chọn sau nhiều lượt thử trên Validation. Nhóm chưa dùng kết quả này để khẳng định một mức sai số tương tự trên xe hoàn toàn mới.

*[Chỉ lần lượt Forest, KNN và baseline trên biểu đồ; dành khoảng 5 giây để người nghe đọc các cột.]*

## Slide 10 — Tăng số cây hoặc độ sâu không luôn tốt hơn

**06:20–07:05 · 45 giây**

Trong những cấu hình đã thử, Forest tốt nhất theo MAE gồm 51 cây, độ sâu tối đa 60, mỗi nút xét 50% số đặc trưng và mỗi lá ít nhất hai mẫu. Độ sâu tối đa là giới hạn cho từng cây; cây có thể dừng sớm hơn nếu không còn phép chia phù hợp.

Cây quyết định tốt nhất đã thử có độ sâu tối đa 55, lá tối thiểu hai mẫu và ngưỡng cải thiện bằng một trăm, theo cách tính giảm SSE chia số mẫu tại nút của dự án.

Đường kết quả cho thấy tăng độ sâu hay số cây không làm MAE giảm đều. Riêng Forest sâu 60, 49 và 51 cây chỉ chênh khoảng 198 đồng MAE. Chênh lệch rất nhỏ này chưa chứng minh 51 cây sẽ tốt hơn khi gặp dữ liệu mới.

## Slide 11 — KNN và Linear: khoảng cách, mục tiêu, hội tụ

**07:05–07:50 · 45 giây**

Với KNN trung bình đều, k bằng hai cho kết quả tốt nhất trong phạm vi đã thử. Khi dùng trọng số nghịch đảo khoảng cách, k bằng năm tốt hơn vì các xe gần được ưu tiên, còn các xe xa có ảnh hưởng nhỏ hơn. Vì vậy, giá trị k phù hợp còn phụ thuộc cách gán trọng số và cách biểu diễn dữ liệu.

Với Linear và Ridge, nhóm thử cả giá gốc và log giá. Sau khi dự đoán log, kết quả được lấy hàm mũ để đổi về VND rồi tính metric.

Những mốc hàng triệu bước trong thực nghiệm hội tụ là **số bước GD tương đương**, được tính nhanh bằng phương pháp phổ cho hàm bậc hai, sau đó kiểm tra gradient đầy đủ. Nhóm không chạy riêng từng triệu vòng. Đạt ngưỡng gradient chỉ xác nhận việc tối ưu hàm mất mát, không bảo đảm MAE thấp.

## Slide 12 — Xe đắt có sai số lớn hơn; cần xem phần đuôi

**07:50–08:35 · 45 giây**

Phân tích các dự đoán Validation đã lưu cho thấy một số xe đắt có sai số lớn, làm RMSE tăng mạnh. Vì vậy, nhóm xem thêm phân bố sai số thay vì chỉ báo một giá trị trung bình.

Với Forest được chọn, trung vị sai số tuyệt đối khoảng 31,13 triệu đồng. Phân vị chín mươi khoảng 176,90 triệu, nghĩa là khoảng 90% mẫu Validation có sai số tuyệt đối không vượt mức này. Khoảng 84,81% mẫu nằm trong biên cộng trừ 20% giá rao.

Các con số mô tả những mẫu đã đánh giá, không bảo đảm cho một chiếc xe cụ thể. Chúng cũng nhắc rằng MAE 93 triệu không có nghĩa mọi xe đều lệch dưới 93 triệu. Những trường hợp lệch lớn cần được đối chiếu cả nhãn giá lẫn đặc điểm xe.

## Slide 13 — Demo dự đoán và cách xem mã nguồn, kết quả

**08:35–09:10 · 35 giây**

Luồng dự đoán nhận file JSON thông tin xe và thời điểm định giá, áp dụng tiền xử lý đã lưu, rồi trả giá rao ước tính cùng thông tin danh mục chưa gặp. Lệnh trên slide dùng KNN trọng số k bằng năm đã có bundle. Nếu thiếu kilomet, có thể nhập null để dùng median Train.

Forest 51 cây sâu 60 chưa có bundle dùng trực tiếp qua CLI; mô hình log tuyến tính cũng còn ở dạng thực nghiệm. Nhóm cung cấp liên kết Colab mã nguồn và thư mục kết quả. Colab là một snapshot nên cần kiểm tra đồng bộ, quyền xem và Git LFS khi lấy các artifact lớn.

*[Giới thiệu lệnh; không tuyên bố đã chạy demo trực tiếp hoặc đọc ra một giá dự đoán chưa được kiểm tra.]*

## Slide 14 — Kết quả đạt được và việc cần hoàn thiện

**09:10–10:00 · 50 giây**

Nhóm đã xây dựng được quy trình từ thu thập đến dự đoán, dữ liệu đa nguồn có truy vết, và các thuật toán cốt lõi tự cài bằng Python, NumPy. Trong phạm vi đã thử, Forest có MAE Validation tốt nhất là khoảng 93,41 triệu đồng; KNN trọng số đã có thể sử dụng qua lệnh dự đoán.

Các việc tiếp theo được ưu tiên theo thứ tự: đối chiếu ngoại lệ và xe đăng lại; chốt cấu hình trước khi thu một Test độc lập mới; đóng gói Forest và mô hình log giá; đồng bộ notebook và bổ sung đánh giá theo thời gian.

Qua thực nghiệm, nhóm nhận thấy chất lượng nhãn, cách chia tập và mục tiêu đánh giá ảnh hưởng trực tiếp đến kết luận. Nhóm đã xác định được cấu hình tốt nhất trên Validation hiện có, nhưng vẫn cần dữ liệu đánh giá độc lập để biết sai số trên xe mới. Phần trình bày của nhóm xin kết thúc. Em cảm ơn thầy và các bạn.

## Năm câu hỏi có thể gặp khi hỏi đáp

Phần này để chuẩn bị trả lời, không đọc trong thời lượng 10 phút.

**1. Tại sao dự đoán giá lại dùng cây quyết định, trong khi cây thường dùng cho phân loại?**

CART có phiên bản hồi quy. Cây chọn phép chia giảm SSE; mỗi lá trả trung bình giá Train trong lá. Đầu ra là một số liên tục. Forest của nhóm cũng kết hợp các cây hồi quy như vậy.

**2. Vì sao chưa thể dùng kết quả Validation để kết luận mô hình đã tốt trên dữ liệu mới?**

Nhóm dùng Validation nhiều lần để chọn siêu tham số, nên điểm tốt nhất có thể hưởng lợi từ chính quá trình chọn. Test hồi cứu lại có lịch sử phát triển dữ liệu. Cần chốt quy trình rồi đánh giá một lần trên Test độc lập mới để có bằng chứng khách quan hơn.

**3. Số kilomet bị thiếu được điền như thế nào; tại sao không điền trước trên toàn bộ dữ liệu?**

Preprocessor điền trung vị kilomet toàn Train là 62.000 km, giữ thêm cờ thiếu và lưu tham số để dùng lại. Nếu tính median từ toàn dữ liệu, thông tin phân bố của tập đánh giá sẽ tham gia học tiền xử lý. Median này là ước lượng thống kê, không phải kilomet đã xác minh của từng xe. Trong thực nghiệm hiện tại, ngưỡng danh mục hiếm là 50 mẫu Train; giá trị mặc định của lớp là 5, nhưng không phải cấu hình artifact này.

**4. Vì sao Forest tốt nhất theo MAE nhưng KNN lại tốt hơn về RMSE?**

MAE lấy trung bình sai số tuyệt đối; RMSE bình phương sai số nên nhạy hơn với một số trường hợp lệch rất lớn. Một mô hình có thể giảm sai số ở nhiều xe nhưng vẫn dự đoán lệch nhiều ở vài xe đắt. Nhóm chọn Forest theo tiêu chí MAE đã đặt ra, đồng thời báo cáo RMSE và phân bố sai số để thấy sự đánh đổi.

**5. Nhóm thực sự tự cài gì và các mốc hàng triệu bước GD có phải là chạy từng vòng không?**

Nhóm tự cài baseline, tiền xử lý, Batch GD cho Linear/Ridge, tìm phép chia CART, bootstrap và lấy mẫu đặc trưng của Forest, tìm láng giềng và gán trọng số KNN, cùng các metric bằng Python/NumPy. Với thực nghiệm hội tụ tuyến tính, phương pháp phổ tính trạng thái tương đương nhiều bước GD của hàm bậc hai, rồi kiểm tra gradient gốc trên toàn Train. Vì vậy báo cáo gọi đó là bước tương đương; không khẳng định đã thực thi từng triệu vòng. Mã log-linear hiện chưa tích hợp vào CLI predict.
