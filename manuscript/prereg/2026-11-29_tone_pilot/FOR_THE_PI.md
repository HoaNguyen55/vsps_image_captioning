# Cụm dấu thanh: một pilot gộp cho ba hướng (gửi thầy, 29/11/2026)

**Mục đích của trang này.** Thầy đã mở lại hướng D5 cho ba hướng sửa lỗi dấu thanh (TONE-FIX: đọc lại vùng cắt có khoá khung chữ; MARK-PROBE: đọc dấu từ đặc trưng thị giác bằng một bộ phân loại tuyến tính; PHASE-VOTE: bỏ phiếu qua bốn lần dịch ảnh nửa ô). Trang này nói kiểm tra trên CPU đã cho thấy gì, một hoặc hai đêm GPU sẽ trả lời được điều gì, khả năng thành công thật sự, và những việc em cần thầy quyết.

**1. Kiểm tra CPU (bước 0) trên các đầu ra đã lưu, không chạy mô hình nào.**
- Con số của sổ quan sát Q14 được tái lập đúng: trong các câu trả lời sai, phần sai chỉ ở dấu là 15,3% (Qwen2.5-VL-7B), 19,1% (Qwen3-VL-8B) và 21,9% (InternVL3-8B).
- Lo ngại về hai cách đặt dấu (hoà/hòa) không ảnh hưởng: quy tắc chấm đã đăng ký coi hai cách là như nhau, chỉ có 0 đến 3 câu thuộc loại này và các câu đó đều đã được tính là đúng.
- Không hướng nào bị loại ở bước 0: mọi ngưỡng đã viết trước đều đạt.
- Có hai dấu hiệu bất lợi. Thứ nhất, với hai mô hình Qwen, chỉ khoảng 20% lỗi dấu nằm trên ảnh bị thu nhỏ. Nếu chỉ thu nhỏ mới làm mất dấu, thì đọc lại vùng cắt trên Qwen tối đa chỉ được 0,85 đến 0,89 điểm EM, dưới ngưỡng +1,0. Thứ hai, tỷ lệ lỗi dấu trên ảnh bị thu nhỏ không cao hơn trên ảnh giữ nguyên kích thước. Với InternVL3 (đọc một ô 448 × 448), trần lý thuyết vẫn còn 4,9 điểm.

**2. Một hoặc hai đêm cho thấy gì.**
- *Đêm 1, khoảng 8,3 đến 9,7 giờ GPU (tối đa 11,6 giờ nếu lượt đọc đầu đã lưu không lặp lại được trên máy chạy):* xem lỗi dấu có thật sự do độ phân giải hay không. Cách làm là cho mô hình đọc lại cùng ảnh ở nửa độ phân giải; phép thử này không cần hộp chữ, và bộ dữ liệu cũng không có hộp chữ. Đêm 1 cũng đo lần đọc lại vùng cắt trên ba mô hình và đo phép thử loại trừ "chỉ cần bật chia ô cho InternVL3".
- *Đêm 2, khoảng 5,4 giờ (8,8 giờ nếu lần giải mã ở lô 4 không lặp lại được):* phép bỏ phiếu theo pha, bộ giải mã ràng buộc theo âm tiết hợp lệ và MARK-PROBE.
- Mọi quy tắc GO/KILL đã cố định trước khi chạy. Chỉ dùng tập dev ViTextVQA (đã dùng trước đây). Tập xác nhận một lần duy nhất là ViTextVQA test; tập này không được đụng tới và cần thầy đồng ý riêng.

**3. Khả năng thật sự (ý kiến của em, chưa hiệu chỉnh).**
- TONE-FIX được GO: khoảng 10–15%.
- PHASE-VOTE được GO: khoảng 5–10%.
- MARK-PROBE được GO: khoảng 10%, nếu có dữ liệu VinText.
- Ít nhất một hướng được GO: khoảng 20–25%.
- Kết quả có khả năng cao nhất (khoảng 75%) là một kết quả cơ chế rõ ràng cho bài đo lường D5. Kết quả đó cho biết vì sao cách xếp hạng lại L1-b không giúp được: do thiếu điểm ảnh, hay do mô hình ngôn ngữ áp đặt dấu theo thói quen.

**4. Cần thầy quyết (kèm đề xuất của em và lựa chọn mặc định).**
- *Mô hình không thuộc họ Qwen:* em đề xuất thầy tự bấm chấp nhận điều khoản Gemma cho google/gemma-3-4b-it trên tài khoản của thầy. Mô hình này đã được ghim phiên bản sẵn. Mặc định nếu thầy không bấm: dùng Qwen3-VL-8B, và kết luận chỉ áp dụng cho các mô hình có phần ngôn ngữ họ Qwen. Aya-Vision-8B chưa được kiểm tra giấy phép và chế độ khoá truy cập.
- *VinText cho MARK-PROBE:* em đề xuất ghi một dòng vào sổ để dùng tập train/validation của VinText làm dữ liệu phát triển, sau khi đọc điều khoản của bộ dữ liệu. Mặc định: không chạy MARK-PROBE.
- *Đáp án tập train ViTextVQA:* trọng tài đã cho phép (CC-542) dùng tệp này làm tiên nghiệm văn bản cho phép thử loại trừ "chọn dạng dấu thường gặp nhất"; không câu train nào được chấm điểm. Thầy không cần quyết mục này.
- *Máy chạy:* em đề xuất thuê một GPU 24 GB nếu quyết định mới nhất của thầy cho phép thuê máy, để pilot không phải chờ và không tranh GPU với bước G2, G3 của O31 trên máy của thầy. Mặc định: chạy trên máy của thầy sau G3.
- *Điều thầy nên biết trước khi đồng ý:* với các lựa chọn mặc định, kết quả có khả năng cao nhất của TONE-FIX là KILL-1, vì trên hai mô hình Qwen phần lợi tối đa có thể đạt được nếu nguyên nhân là mất điểm ảnh (0,85 và 0,89 điểm) thấp hơn ngưỡng +1,0. Sản phẩm hữu ích khi đó là một kết quả cơ chế cho bài đo lường D5, không phải một phương pháp.
