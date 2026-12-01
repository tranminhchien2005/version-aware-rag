# Hỏi đáp tài liệu Python có nhận biết phiên bản

Báo cáo thực nghiệm, cập nhật ngày 24/11/2026

## Bài toán

Một lập trình viên hỏi liệu thư viện chuẩn Python 3.10 có sẵn `tomllib`. Tài liệu 3.11 nêu rõ mốc bổ sung module, trong khi kho 3.10 của hệ thống chỉ có trang về asyncio. Chọn nguồn theo độ gần nghĩa có thể dẫn tới việc sử dụng hướng dẫn của bản mới cho bản cũ. Lọc tuyệt đối theo URL lại có thể loại cả ghi chú ghi nhận chính sự thay đổi mà người dùng đang hỏi. [Tài liệu tomllib](https://docs.python.org/3.11/library/tomllib.html)

Nghiên cứu khảo sát hai câu hỏi. Khi giữ cùng model sinh, prompt và ngân sách ngữ cảnh, lọc nguồn theo phiên bản thay đổi khả năng lấy đủ bằng chứng như thế nào? Khi giữ đúng bản nháp và nguồn, bước kiểm chứng tránh được bao nhiêu câu trả lời sai và từ chối nhầm bao nhiêu câu đúng?

## Dữ liệu và phương pháp

Lewis và cộng sự nghiên cứu việc kết hợp truy xuất với sinh văn bản trong RAG. Trong đồ án này, bộ mã hóa câu hỏi và Gemini được sử dụng với trọng số có sẵn. Phần cài đặt của đồ án là thu thập snapshot tài liệu, liên kết đoạn với phiên bản, quy định điều kiện dùng nguồn và thiết kế phép so sánh ghép cặp. [Lewis và cộng sự, 2020](https://arxiv.org/abs/2005.11401)

Kho có 3 trang HTML, 80 đơn vị cha và 368 đoạn. Trang asyncio-task đóng góp 158 đoạn cho Python 3.10 và 196 đoạn cho 3.11. Trang tomllib 3.11 đóng góp 14 đoạn. Mỗi đoạn giữ ID, URL, phiên bản và liên kết tới mục cha. Manifest lưu hash byte HTML để phân biệt snapshot, kể cả khi URL vẫn giữ nguyên. [Cấu hình](../config.json)

MiniLM đa ngôn ngữ mã hóa câu hỏi và đoạn thành vector đơn vị 384 chiều. Điểm xếp hạng là tích vô hướng. Cấu hình A xếp hạng toàn kho. B chọn ứng viên hợp lệ trước top-k, lấy tối đa năm đoạn mỗi phiên bản. Khi so sánh, B xen kẽ hai danh sách rồi khử trùng. Ngân sách ngữ cảnh 1.500 hoặc 3.000 token được đo bằng tokenizer embedding trên bằng chứng đã tuần tự hóa. Usage của Gemini được ghi riêng.

Nguồn thông thường áp dụng cho đúng phiên bản của nó. Với ghi chú lịch sử, người duyệt xác nhận sự kiện, nguồn và các phiên bản đích trước khi lập chỉ mục. Snapshot dùng cho báo cáo này có 67 ứng viên và 0 ghi chú lịch sử được duyệt.

C dùng đúng bản B trong lượt ghép cặp. Code kiểm tra điều kiện áp dụng của nguồn, đối chiếu verdict với ID claim và buộc bản trả lời bao phủ các phiên bản được hỏi. Gemini kiểm tra nội dung và điều kiện trong từng nhận định. Nếu một claim bị bác bỏ, thiếu căn cứ hoặc thiếu phiên bản trong bản so sánh, hệ thống từ chối công bố bản nháp. API hoặc schema lỗi được ghi thành trạng thái lỗi riêng.

## Quan sát trên tập phát triển

Ngày 24/11, chủ dự án hoàn thành rà soát 12 câu dev thuộc 4 nhóm. Sáu câu có đáp án, ba câu thiếu bằng chứng, hai câu cần hỏi lại và một câu ngoài phạm vi. Đối chiếu với nhật ký truy xuất cho thấy A và B đều lấy đủ nguồn trong top 5 trên 6/6 câu có đáp án. Ở dev06, B xếp nguồn ở hạng 3 còn A xếp hạng 4. Ở dev12, cả hai lấy được một trong hai đoạn hợp lệ ngay hạng 1. Các số liệu này đo truy xuất trên dev. Độ đúng của đầu ra A/B/C cần được đánh giá riêng trên test. [Thứ hạng theo câu](../results/dev_reviewed_retrieval_20261124.json)

Trong lượt chạy offline ngày 24/11, 9 câu dev đi tới bước truy xuất. Sau khi áp giới hạn ngữ cảnh, mỗi cấu hình đưa tổng cộng 50 lượt đoạn vào ngữ cảnh. Với A, 10/50 lượt đoạn (20%) không hợp lệ cho bất kỳ phiên bản nào được hỏi. Chúng tập trung ở dev02 (5), dev06 (2) và dev11 (3). Với B, số tương ứng là 0/50. Trong 9 câu, A có nguồn hợp lệ cho đủ các phiên bản ở 8 câu, B ở 9 câu. Một đoạn lặp ở hai câu được tính hai lượt. Đây là phép đo việc thực thi bộ lọc trên dev. Độ đúng về nội dung vẫn phụ thuộc đoạn có nói về API được hỏi và câu trả lời có bám vào đoạn đó hay không. [Bảng đếm và ID nguồn theo câu](../results/dev_version_diagnostics_20261124.json)

| Câu | A | B | Ý nghĩa |
|---|---|---|---|
| dev02, tomllib ở 3.10 | 5/5 đoạn thuộc trang tomllib 3.11 | 5/5 đoạn thuộc trang asyncio 3.10 | Đúng phiên bản vẫn có thể sai chủ đề. Phép thử giả định cho phép một ghi chú lịch sử đưa nó lên hạng 1. Người dùng giữ ghi chú chờ duyệt. |
| dev03, ghi file TOML ở 3.11 | Nguồn được duyệt ở hạng 4 | Cùng nguồn ở hạng 4 | Người duyệt đã xác nhận đáp án và ID nguồn. Đây là một quan sát về truy xuất. |
| dev07, so sánh TaskGroup | Ghi chú gắn với chính lớp ở hạng 2 | Cùng ghi chú ở hạng 4 | Cả hai tìm được mốc bổ sung trong tài liệu 3.11. Với chính sách hiện hành, ghi chú thường này chỉ hợp lệ cho 3.11. |

Trong 12 câu dev, chính sách đầu vào yêu cầu làm rõ 2 câu và xác định 1 câu ngoài phạm vi. Có thể tái tạo cả thứ hạng và số đếm bằng `python -m scripts.prepare_dev_review --out results/dev_retrieval_repeat.jsonl --summary-out results/dev_versions_repeat.json` từ môi trường dự án. Chọn hai tên tệp mới cho mỗi lượt. [Nhật ký truy xuất](../results/dev_retrieval_scope_fix_20261124.jsonl)

Trên một lượt tích hợp Gemini đã lưu về việc ghi TOML, B dùng 1.227 token. Verifier dùng thêm 1.232 token và giữ bản nháp. Tổng logic cho C là 2.459 token. Câu trong log có cách diễn đạt gần dev03. Lượt này chạy trước thay đổi mới về độ phủ phiên bản. Không thể ước lượng chi phí trung bình hay độ chính xác từ một lượt. [Nhật ký API](../results/live_smoke.json)

## Thiết kế phép đánh giá độc lập

Bộ test đã duyệt có 24 câu thuộc 8 nhóm API tách theo họ với tập dev. Có 20 câu có đáp án trong kho, 2 câu cần làm rõ, 1 câu ngoài phạm vi và 1 câu thiếu bằng chứng. Dev và test dùng cùng snapshot tài liệu. Test tập trung vào asyncio. [Phiếu đối chiếu](PHIEU_DOI_CHIEU.md)

Đã đóng băng câu hỏi, đáp án, nguồn và kế hoạch trước khi chạy. Mỗi câu được chạy một lần với seed kế hoạch 2026. A và B dùng cùng cấu hình sinh. C kiểm chứng lại đúng bản nháp B và các đoạn đã cấp cho B. Sau lượt chạy, Codex đối chiếu đầu ra với đáp án và đoạn dẫn để đề xuất điểm. Ngày 24/11, chủ dự án duyệt cả 17 mục. Các lượt có cùng câu hỏi, bản trả lời, nhận định và bằng chứng được gộp để duyệt, sau đó ánh xạ điểm về 23 mã lượt. 49 lượt khác giữ trạng thái hành động đã ghi. Phép chấm có một người duyệt. [Phiếu và căn cứ cho từng điểm](PHIEU_DUYET_DIEM_TEST24.md)

## Truy xuất trên tập test đã đóng băng

Trên 20 câu test có đáp án, A đưa đủ ít nhất một bộ ID nguồn chuẩn vào ngữ cảnh ở 4 câu (20%), B ở 7 câu (35%). Cả hai cùng đạt ở 4 câu, chỉ B đạt ở test07, test17 và test22, còn 13 câu đều thiếu ít nhất một đoạn chuẩn. Trong bốn câu cần hai đoạn, cả A và B chỉ lấy đủ hai đoạn cho test09. Cách đếm dùng ngữ cảnh thực sự được chuyển cho bước sinh, tối đa 5 đoạn cho một phiên bản và 10 đoạn cho câu so sánh.

Phép đo dùng nhãn và chỉ mục đã khóa, với 0 lượt gọi Gemini. Những đoạn tương đương ngoài bộ ID đã duyệt vẫn có thể chứa câu trả lời. Do đó số đếm trên chỉ đo khả năng tìm đủ nguồn chuẩn trong mẫu này. Phần dưới đối chiếu các cặp B/C với điểm đã duyệt để đánh giá bước kiểm chứng. [Nhật ký từng câu và mã snapshot](../results/test24_frozen_retrieval_20261124.json)

## Kết quả chạy Gemini ngày 24/11

Đã chạy đúng một lần trên 24 câu test đã khóa với `gemini-3.5-flash-lite`. Cả 72 bản ghi đều khớp snapshot và các danh sách nguồn đều khớp lượt đo offline. Trong bảng sau, “đúng hành động” đếm số lần trạng thái đầu ra trùng nhãn chuẩn của câu hỏi. Để được tính đúng về nội dung, câu trả lời phải nêu đủ ý theo đáp án và đúng điều kiện áp dụng.

| Kết quả trên 24 câu | A | B | C |
|---|---:|---:|---:|
| Trả lời | 8 | 9 | 6 |
| Từ chối vì thiếu bằng chứng | 8 | 6 | 7 |
| Hỏi lại phiên bản | 2 | 2 | 2 |
| Báo ngoài phạm vi | 1 | 1 | 1 |
| Lỗi xử lý hoặc dịch vụ | 5 | 6 | 8 |
| Đúng hành động | 12/24 | 13/24 | 10/24 |

Trong 9 bản B có câu trả lời, C giữ 6 bản, từ chối test05 và gặp lỗi khi kiểm chứng test07, test14. Ở test05, nhận định B viết được gắn nhãn supported, nhưng bản nháp thiếu phần Python 3.10 của câu so sánh nên quy tắc độ phủ yêu cầu C từ chối. Sáu lỗi còn lại của C được kế thừa từ B. Có 13 yêu cầu mô hình thất bại sau các lần thử, gồm 12 lỗi 429 và một lỗi 503. Các lỗi dịch vụ này ảnh hưởng đến độ bao phủ và khả năng so sánh độ đúng giữa các cấu hình.

Nhật ký ghi 51 yêu cầu mô hình và tổng cộng 71 lần gửi khi tính cả thử lại. Phần usage quan sát được là 56.889 token. Một số yêu cầu lỗi thiếu usage nên chưa có tổng chi phí xác thực. Có thể đối chiếu từng mã lượt trong gói chứa nhật ký, câu hỏi đã khóa, phiếu đã duyệt và bảng tổng hợp. [Gói kết quả đã chấm](../results/test24_gemini_scored_20261124.zip)

## Chất lượng câu trả lời theo điểm đã duyệt

| Phép đo | A | B | C |
|---|---:|---:|---:|
| Đúng và đủ trên các câu có đáp án | 6/20 | 7/20 | 6/20 |
| Đúng và đủ trong số đã trả lời | 6/8 | 7/9 | 6/6 |
| Có trả lời trên toàn bộ tập | 8/24 | 9/24 | 6/24 |
| Trả lời có nhận định gán sai phiên bản | 0/8 | 0/9 | 0/6 |
| Liên kết chứng minh được nhận định / số liên kết | 11/12 | 13/13 | 9/9 |
| Nhận định có đủ căn cứ / số nhận định | 9/10 | 12/12 | 8/8 |
| Lượt kết thúc bằng lỗi / toàn bộ tập | 5/24 | 6/24 | 8/24 |

Trên 20 câu có đáp án, B trả lời đúng thêm một câu so với A (35% so với 30%). Trong 9 bản nháp B đã trả lời, người duyệt chấm 7 bản đúng và 2 bản thiếu ý. C công bố 6 bản đúng, từ chối 1 bản thiếu ý (test05) và gặp lỗi dịch vụ ở 2 bản còn lại (test07 đúng, test14 thiếu ý). Vì vậy C đạt 6/6 trên phần công bố và 6/20 trên toàn bộ câu có đáp án.

Ở test05, liên kết chứng minh đúng nhận định về Python 3.11 nhưng câu hỏi yêu cầu so sánh với 3.10. Điểm cho nguồn và điểm đủ ý được chấm riêng. Ở test14, B nêu hậu quả task có thể biến mất nhưng bỏ sót cơ chế tham chiếu yếu. Ở test17, A mô tả kết quả “sớm nhất” nhưng thiếu ý “tiếp theo trong các awaitable còn lại”, và đoạn minh họa chưa đủ chứng minh quy tắc đó. Các trường hợp này giải thích vì sao điểm trích dẫn và độ đúng đầu cuối có thể khác nhau. Điểm theo cấu hình và nhóm câu nằm trong `metrics_final.json`. [Gói kết quả đã chấm](../results/test24_gemini_scored_20261124.zip)

## Giới hạn và kết luận

Kho chỉ có ba trang tài liệu, độ phủ lệch giữa hai phiên bản. Trên bộ test này, lọc phiên bản đưa đủ bộ nguồn chuẩn vào ngữ cảnh ở thêm 3/20 câu. C phát hiện được một câu so sánh thiếu phiên bản. Sáu câu C công bố đều đúng theo phiếu đã duyệt. Chỉ có một lần chạy và một người duyệt điểm. Cùng nhà cung cấp đảm nhiệm cả sinh lẫn kiểm chứng, còn lỗi dịch vụ làm giảm số câu tới được người dùng. Chưa thể khái quát kết quả sang phiên bản, thư viện hay nhà cung cấp khác.
