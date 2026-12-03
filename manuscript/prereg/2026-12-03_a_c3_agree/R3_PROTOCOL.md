# Quy trình cho người gán nhãn mới, bản dành cho thầy

- **Phiên bản:** 3, viết ngày 03/12/2026 (giờ Việt Nam).
- **Bản tiếng Anh:** `R3_PROTOCOL_en.md`, cùng nội dung.
- **Hiệu lực:** quy trình có hiệu lực từ khi điều phối viên ghi mã băm của tệp này lên nhật ký. Dòng nhật ký đó phải có **trước buổi gán đầu tiên** của người gán mới. Nếu người gán mới đến mà dòng đó chưa có, buổi gán chờ cho tới khi có.
- **Ai đọc tệp này:** thầy và điều phối viên. **Người gán mới không được xem tệp này.** Người gán mới chỉ nhận các đoạn trong khung "Gửi người gán mới" ở mục 9; thầy in riêng các đoạn đó, hoặc mở riêng chúng.

## 1. Vì sao cần quy trình này

Câu trả lời của người gán mới chỉ dùng được trong bài khi người đó gán **độc lập**. Nghĩa là:
- không ai nói thêm gì về nghiên cứu ngoài hướng dẫn viết và các lời nhắn in sẵn;
- không ai nhìn màn hình khi người đó gán;
- trên máy không có trang gán nhãn nào khác đang mở.

Lần gán 150 ảnh trước đây không dùng được vì màn hình của người gán đã được nhìn trong lúc gán, và lời kể của người gán đến sau hạn đã định. Quy trình này tránh lặp lại hai điều đó.

## 2. Ai được làm người gán mới

- Không phải tác giả của bài A.
- Chưa đọc bài A, bản thảo, tệp kết quả, slide hay tài liệu nào của nghiên cứu này.
- Khuyến nghị: không phải người đồng nghiệp đã gán 150 ảnh ngày 18/11/2026.
- Đọc được tiếng Việt, vì trang gán nhãn dùng tiếng Việt.
- Thầy ghi các sự kiện về người đó theo câu hỏi Q2: quan hệ với các tác giả, cách mời, có trả công hay không, đọc được những ngôn ngữ nào, đã từng đọc gì về nghiên cứu. Bài báo in các sự kiện này.

## 3. Lời mời

Khi mời, thầy dùng đúng đoạn sau, không thêm gì:

> "Mình cần một người gán nhãn ảnh cho một nghiên cứu. Mỗi câu hỏi là một ảnh và tên một đồ vật; bạn chọn một trong các nút theo hướng dẫn viết sẵn. Tổng cộng khoảng 10 đến 20 giờ, chia thành nhiều buổi, làm trên máy tính của mình. [Có trả công: … / Không trả công.]"

Khi mời, thầy **không nói**: tên bài báo; mục đích hay giả thuyết của nghiên cứu; bất kỳ kết quả hay con số nào; việc có câu hỏi kiểm tra; việc một đồ vật có được nhắc tới trong câu mô tả hay không; việc thầy đang gán lại.

## 4. Đồng ý bằng văn bản

Khuyến nghị: người gán mới ký đoạn đồng ý ở mục 9 (đoạn "Đồng ý") **trước buổi đầu tiên**. Nếu không có chữ ký, câu trả lời của người đó chỉ được dùng trong bài dưới dạng số liệu tổng hợp và không được công bố (mặc định của câu hỏi Q7).

## 5. Trước mỗi buổi, theo thứ tự

1. Thầy báo điều phối viên: **"R3 có mặt"**.
2. Điều phối viên kiểm tra rằng dòng nhật ký của tệp này đã có. Chưa có thì buổi chờ.
3. Điều phối viên làm **phép kiểm tra "chỉ một trang gán nhãn"** (lệnh cụ thể ở mục 11):
   - không có chương trình nào đang dùng các cổng 8790, 8791, 8792 và 8793;
   - tệp khởi động `~/.bashrc` không có dòng nào tự mở trang gán nhãn;
   - ghi số dòng và mã băm của tệp gán lại của thầy.

   **Trang gán lại của thầy (cổng 8791) đóng trong suốt buổi của người gán mới.** Phép kiểm tra không đạt thì buổi không bắt đầu.
4. Điều phối viên mở trang của người gán mới, đúng một trang, ở cổng 8792, rồi kiểm tra rằng chỉ có đúng một chương trình trang gán nhãn đang chạy, với đúng tên người gán R3. Điều phối viên ghi lệnh và giờ bắt đầu lên nhật ký.
5. Thầy đóng mọi cửa sổ trình duyệt khác và mọi tệp đang mở trên máy. Chỉ để lại một thẻ: `http://localhost:8792/`.
6. Thầy đưa cho người gán: **hướng dẫn viết hiện có** (điều phối viên ghi tên tệp và mã băm của nó vào cùng dòng nhật ký với tệp này) và **các lời nhắn in sẵn** ở mục 9. Thầy đưa văn bản, **không giải thích lại bằng lời**.

## 6. Trong buổi

**Thầy được:**
- ở trong phòng, nhưng không ngồi cạnh và không nhìn màn hình;
- khi có trục trặc kỹ thuật (trang không tải, máy treo): gọi điều phối viên, không đọc câu trả lời trên màn hình;
- khi người gán hỏi về cách trả lời một câu: chỉ nói đúng lời nhắn L3 ở mục 9.

**Thầy không được:**
- nhìn màn hình hay câu trả lời của người gán;
- nói bất cứ điều gì về: tên bài báo; mục đích, giả thuyết hay kết quả của nghiên cứu; bất kỳ con số nào; việc có câu hỏi kiểm tra hay câu hỏi lặp lại; việc một đồ vật có được các mô hình hay các câu mô tả nhắc tới hay không; việc thầy đang gán lại; câu trả lời nào là đúng;
- khen hay chê tốc độ hay câu trả lời; giục người gán làm nhanh;
- mở trang 8791 hay bất kỳ trang, tệp nào khác trên máy trong buổi;
- dùng hay cho phép dùng công cụ hỗ trợ (tra cứu, từ điển, dịch, công cụ trí tuệ nhân tạo).

**Người gán:** làm một mình; không dùng điện thoại hay công cụ nào để tra cứu; không chụp màn hình.

**Phần luyện tập:** người gán làm phần luyện tập có sẵn trên trang **trước** câu hỏi chính đầu tiên. Nếu lỡ trả lời câu chính trước khi luyện tập, không xoá và không làm lại; điều phối viên ghi lại số câu đó, và bài báo nêu ra.

**Nghỉ:**
- Nghỉ ngắn, tối đa 30 phút, trong phòng: người gán thu nhỏ cửa sổ trình duyệt; thầy không chạm vào máy.
- Nghỉ quá 30 phút, hoặc người gán ra khỏi phòng: kết thúc buổi (mục 7). Lần sau làm tiếp từ chỗ dừng.
- Khuyến nghị, không bắt buộc: mỗi buổi không quá 2 giờ, nghỉ khoảng 10 phút sau mỗi giờ.

## 7. Kết thúc buổi

1. Người gán nói "xong buổi" (hoặc nghỉ quá 30 phút).
2. Thầy báo điều phối viên.
3. Điều phối viên dừng trang 8792 và ghi lên nhật ký: giờ dừng; số dòng và mã băm tệp gán lại của thầy, phải **không đổi** so với lúc bắt đầu; số dòng và mã băm tệp của người gán mới.
4. Thầy không tự mở lại trang.

## 8. Sau mỗi buổi

- **Trong 24 giờ:** thầy viết lời xác nhận theo mẫu ở mục 10.
- **Trong 72 giờ:** người gán viết vài dòng kể lại theo mẫu L6 ở mục 9; thầy chuyển **nguyên văn** cho điều phối viên.
- **Nếu thiếu, trễ, hoặc lời xác nhận cho thấy có sai khác** so với quy trình: câu trả lời của buổi đó vẫn được giữ, nhưng được ghi là "không theo đăng ký" (post hoc), và bài báo nêu rõ sai khác. Đây là mặc định; thầy có thể chọn bỏ hẳn buổi đó (câu hỏi Q5).
- **Thầy không xem câu trả lời của người gán mới, và không mở trang của người đó, cho tới khi cả thầy và người gán mới đều gán xong.** Bài báo ghi đây là một cam kết dựa trên sự tin cậy.

## 9. Khung "Gửi người gán mới" (in riêng; chỉ phần này được đưa cho người gán)

> **L1. Trước buổi đầu tiên.** "Cảm ơn bạn đã nhận lời. Bạn sẽ xem lần lượt từng ảnh, mỗi ảnh kèm tên một đồ vật. Bạn chọn một trong các nút theo hướng dẫn viết đi kèm. Bạn đọc hướng dẫn trước, rồi làm phần luyện tập trước khi vào phần chính. Bạn làm một mình, theo những gì bạn thấy trong ảnh; mỗi câu không giới hạn thời gian. Xin bạn không dùng điện thoại, từ điển, công cụ tra cứu hay công cụ trí tuệ nhân tạo, và không chụp màn hình."
>
> **L2. Sau phần luyện tập.** "Phần luyện tập đã xong. Bây giờ bạn làm phần chính, theo cùng cách. Câu trả lời được lưu tự động."
>
> **L3. Khi bạn hỏi về cách trả lời một câu.** "Bạn làm theo hướng dẫn viết và theo những gì bạn thấy trong ảnh. Mình không giải thích thêm được."
>
> **L4. Nghỉ.** "Bạn nghỉ lúc nào cũng được. Nghỉ ngắn thì bạn thu nhỏ cửa sổ trình duyệt. Nếu nghỉ quá 30 phút hoặc ra khỏi phòng thì buổi này kết thúc, lần sau bạn làm tiếp từ chỗ dừng."
>
> **L5. Kết thúc buổi.** "Cảm ơn bạn. Trong vòng 72 giờ, bạn viết giúp vài dòng theo mẫu dưới đây."
>
> **L6. Mẫu lời kể của người gán.** "Buổi ngày …, từ … giờ đến … giờ. Tôi gán một mình: có / không. Có ai nhìn màn hình của tôi không: … . Ngoài hướng dẫn viết và các lời nhắn in sẵn, có ai nói gì với tôi về các câu hỏi hay về nghiên cứu không: … . Tôi có dùng điện thoại, công cụ tra cứu hay công cụ trí tuệ nhân tạo không: … . Có điều gì bất thường không (trang lỗi, bị ngắt, có người vào phòng…): … . Ký tên: … ."
>
> **L7. Khi bạn đã gán xong toàn bộ.** "Bạn đã gán xong. Cảm ơn bạn rất nhiều."
>
> **Đồng ý.** "Tôi, …, đồng ý để các câu trả lời gán nhãn của tôi được dùng trong một bài báo khoa học dưới dạng số liệu tổng hợp. Tên tôi không được công bố. Về việc công bố các câu trả lời của tôi (không kèm tên và không kèm thông tin thời gian) cùng bài báo: đồng ý / không đồng ý. Ngày …, ký tên …"

## 10. Mẫu xác nhận của thầy (sau mỗi buổi, trong 24 giờ)

> "Buổi gán của người gán mới ngày …, từ … giờ đến … giờ (giờ Việt Nam).
> 1. Người gán làm một mình; tôi không nhìn màn hình và không ngồi cạnh: đúng / không đúng (ghi rõ).
> 2. Tôi chỉ đưa hướng dẫn viết và các lời nhắn in sẵn. Tôi **không nói gì** về: việc một đồ vật có được nhắc tới hay không (lớp được nhắc và không được nhắc), các câu hỏi kiểm tra ẩn, giả thuyết của nghiên cứu, hay bất kỳ kết quả nào: đúng / không đúng (ghi rõ những gì đã nói).
> 3. Không có công cụ nào (tra cứu, từ điển, dịch, trí tuệ nhân tạo) được dùng; trình duyệt chỉ mở một thẻ của trang gán nhãn: đúng / không đúng.
> 4. Trang gán lại của tôi không mở trong buổi: đúng / không đúng.
> 5. Điều khác thường, nếu có: … .
> Ký tên: … ."

## 11. Phần kỹ thuật cho điều phối viên: kiểm tra "chỉ một trang gán nhãn"

Chạy trong thư mục gốc của kho mã. Mỗi kết quả được ghi lên nhật ký. Một kiểm tra không đạt thì dừng, không mở trang.

**Trước khi mở trang của người gán mới:**
```
ss -ltnp | grep -E ':(8790|8791|8792|8793)\b'       # phải rỗng (kể cả máy chủ ghép cặp của bài B, cũng dùng 8792)
pgrep -af 'obj_rater/server.py'                      # phải rỗng
grep -n 'server.py' ~/.bashrc                        # phải rỗng
wc -l ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl
sha256sum ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl
```
(Phiên top-up: thay `xm600_relabel_base` bằng `xm600_relabel_topup` ở mọi lệnh. Phiên top-up chỉ mở sau khi phiên base xong. Nếu tệp `labels_PI2.jsonl` chưa có thì ghi "chưa có".)

**Mở trang** (chạy nền, giữ số tiến trình):
```
python3 tools/obj_rater/server.py --dir ~/vsps_labels/xm600_relabel_base --annotator R3 --port 8792
pgrep -af 'obj_rater/server.py'                      # đúng một dòng, có --annotator R3 và --port 8792
```

**Dừng trang:** dừng đúng tiến trình đó; rồi:
```
ss -ltnp | grep -E ':(8790|8791|8792|8793)\b'       # phải rỗng
wc -l ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl    # phải bằng lúc trước
sha256sum ~/vsps_labels/xm600_relabel_base/labels_PI2.jsonl # phải bằng lúc trước
wc -l ~/vsps_labels/xm600_relabel_base/labels_R3.jsonl
sha256sum ~/vsps_labels/xm600_relabel_base/labels_R3.jsonl
```

**Theo chiều ngược lại, trước mỗi buổi gán lại của thầy:** cùng phép kiểm tra "trước khi mở trang"; ghi số dòng và mã băm tệp của người gán mới, phải không đổi sau buổi của thầy; trang của thầy mở ở cổng 8791, chỉ khi người gán mới không có mặt.

Chỉ số dòng và mã băm được đọc. Không ai đọc nội dung các tệp nhãn trong lúc gán.

## 12. Hạn chót

Hạn chót do thầy chọn ở câu hỏi Q1. Đề xuất mặc định: **06:59 sáng ngày 01/02/2027, giờ Việt Nam** (23:59 UTC ngày 31/01/2027). Hạn chót không thay cho việc "gán xong": các phép tính chỉ chạy sau khi cả hai người gán xong, trừ khi thầy trả lời "có" ở câu Q1 (b).
