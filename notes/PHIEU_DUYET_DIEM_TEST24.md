# Phiếu duyệt điểm đề xuất cho 24 câu test

Codex đã đối chiếu 23 lượt có câu trả lời với đáp án chuẩn và nội dung từng đoạn được dẫn. Có 17 mục để đọc vì một số lượt B và C trùng cả câu trả lời, nhận định và bằng chứng. 49 lượt còn lại đã có trạng thái hành động trong log. Ngày 24/11/2026, chủ dự án duyệt toàn bộ 17 mục với điểm đã đề xuất. Phần dưới lưu căn cứ lúc đề xuất. [Kết quả tổng hợp sau duyệt](../results/test24_metrics_final.md)

| Cấu hình | Đúng trong số đã trả lời | Đúng trên 20 câu có đáp án | Liên kết chứng minh được ý | Nhận định có đủ căn cứ |
|---|---:|---:|---:|---:|
| A | 6/8 | 6/20 | 11/12 | 9/10 |
| B | 7/9 | 7/20 | 13/13 | 12/12 |
| C | 6/6 | 6/20 | 9/9 | 8/8 |

Không ghi nhận trường hợp nào gán một nhận định đã viết cho sai phiên bản. Ở test05, lỗi là bỏ sót phiên bản được hỏi. Giữ nguyên cách đo truy xuất theo bộ ID nguồn đã khóa.

## Các mục cần xem kỹ

- **test05 A và B** nêu đúng thay đổi ở 3.11 nhưng thiếu vế 3.10. Đề xuất chấm thiếu ý cho cả hai, giữ điểm nguồn cho nhận định đã viết.
- **test14 B** mô tả hậu quả task biến mất nhưng thiếu cơ chế tham chiếu yếu. Nguồn chứng minh phần B thực sự viết.
- **test17 A** là mục dễ có hai cách chấm nhất. Dưới tiêu chí đủ ý, “sớm nhất” chưa thể hiện “tiếp theo trong phần còn lại”. Hãy xem cả ví dụ mã và quyết định riêng điểm nội dung và điểm nguồn.

## Đối chiếu từng mục

Mỗi dòng dẫn nguồn dưới nhận định cho biết ID đoạn trích, phiên bản và kết luận đề xuất. Đọc nguyên văn các đoạn đã cấp trong `review.jsonl` trong [gói của lượt chạy](../results/test24_gemini_scored_20261124.zip).

### test01 · A

Trong Python 3.10, tài liệu mô tả việc truyền thẳng đối tượng coroutine vào asyncio.wait như thế nào?

Ý chuẩn: Việc truyền trực tiếp coroutine vào wait đã bị đánh dấu deprecated.

- **c1** (Python 3.10) Trong Python 3.10, việc truyền trực tiếp các đối tượng coroutine vào asyncio.wait đã bị đánh dấu là lỗi thời (deprecated) từ phiên bản 3.8 và sẽ bị loại bỏ ở phiên bản 3.11.
  - Đủ căn cứ · [note_4b1015138a44fbfd2897](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait)

**Đề xuất: đúng và đủ.** Ghi chú 3.10 nêu cả mốc deprecated từ 3.8 và kế hoạch loại bỏ ở 3.11. Câu trả lời mô tả đúng tài liệu của bản được hỏi.

### test03 · A

So sánh quy định truyền trực tiếp coroutine vào asyncio.wait trong Python 3.10 và 3.11.

Ý chuẩn: Ở 3.10 cách gọi này đã bị đánh dấu deprecated. Ở 3.11 cách gọi này bị cấm.

- **c1** (Python 3.10) Trong Python 3.10, việc truyền trực tiếp các đối tượng coroutine vào asyncio.wait bị cảnh báo là deprecated kể từ phiên bản 3.8 và sẽ bị loại bỏ ở phiên bản 3.11.
  - Đủ căn cứ · [note_4b1015138a44fbfd2897](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait)
- **c2** (Python 3.11) Trong Python 3.11, việc truyền trực tiếp các đối tượng coroutine vào asyncio.wait bị cấm.
  - Đủ căn cứ · [ch_9d1d98f82de76e323f85](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)
  - Đủ căn cứ · [note_16c13df261be4350998d](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)

**Đề xuất: đúng và đủ.** Hai nhận định phân biệt rõ deprecated ở 3.10 và forbidden ở 3.11. Cả hai đoạn được dẫn cho 3.11 đều nêu trực tiếp quy định cấm.

### test03 · B, C

So sánh quy định truyền trực tiếp coroutine vào asyncio.wait trong Python 3.10 và 3.11.

Ý chuẩn: Ở 3.10 cách gọi này đã bị đánh dấu deprecated. Ở 3.11 cách gọi này bị cấm.

- **c1** (Python 3.10) Trong Python 3.10, việc truyền trực tiếp các đối tượng coroutine vào asyncio.wait bị coi là không được khuyến khích (deprecated).
  - Đủ căn cứ · [note_4b1015138a44fbfd2897](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait)
- **c2** (Python 3.11) Trong Python 3.11, việc truyền trực tiếp các đối tượng coroutine vào asyncio.wait đã bị cấm hoàn toàn (forbidden).
  - Đủ căn cứ · [ch_9d1d98f82de76e323f85](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)

**Đề xuất: đúng và đủ.** Mỗi phiên bản có một nhận định và một đoạn đúng phiên bản nêu trực tiếp quy định tương ứng.

### test05 · A

Tên ngoại lệ timeout trong tài liệu asyncio.wait_for thay đổi thế nào giữa Python 3.10 và 3.11?

Ý chuẩn: Tài liệu 3.10 ghi asyncio.TimeoutError. Tài liệu 3.11 ghi TimeoutError.

- **c1** (Python 3.11) Trong Python 3.11, asyncio.wait_for thay đổi thành ném ngoại lệ TimeoutError thay vì asyncio.TimeoutError.
  - Đủ căn cứ · [note_5f68deb6941c8af9d028](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for)
  - Đủ căn cứ · [ch_3a5f0bc7f76ed3a4ef67](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for)

**Đề xuất: thiếu ý.** Hai nguồn 3.11 đều chứng minh nhận định đã viết về thay đổi tên ngoại lệ. Câu hỏi yêu cầu so sánh; bản trả lời chưa gắn asyncio.TimeoutError với Python 3.10.

### test05 · B

Tên ngoại lệ timeout trong tài liệu asyncio.wait_for thay đổi thế nào giữa Python 3.10 và 3.11?

Ý chuẩn: Tài liệu 3.10 ghi asyncio.TimeoutError. Tài liệu 3.11 ghi TimeoutError.

- **c1** (Python 3.11) Trong Python 3.11, asyncio.wait_for raises TimeoutError instead of asyncio.TimeoutError.
  - Đủ căn cứ · [note_5f68deb6941c8af9d028](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for)

**Đề xuất: thiếu ý.** Nguồn 3.11 chứng minh nhận định đã viết. Cụm “instead of” nêu tên cũ nhưng không xác định đó là tên tài liệu Python 3.10 ghi. Bản so sánh thiếu vế 3.10.

### test07 · B

Trên Python 3.10, await asyncio.sleep(1, result=7) trả về gì?

Ý chuẩn: Coroutine trả lại giá trị result là 7.

- **c1** (Python 3.10) Trên Python 3.10, nếu tham số result được cung cấp, await asyncio.sleep(1, result=7) trả về giá trị của result cho người gọi khi coroutine hoàn thành.
  - Đủ căn cứ · [ch_815dfbec1db9a6d0f5f1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.sleep)
- **c2** (Python 3.10) Trên Python 3.10, await asyncio.sleep(1, result=7) trả về 7.
  - Đủ căn cứ · [ch_815dfbec1db9a6d0f5f1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.sleep)

**Đề xuất: đúng và đủ.** Cùng một đoạn nói sleep trả giá trị result. Áp dụng với result=7 chứng minh được cả quy tắc lẫn kết quả 7.

### test09 · A

So sánh Python 3.10 và 3.11: asyncio.sleep còn tham số loop không?

Ý chuẩn: Tham số loop đã bị loại bỏ ở 3.10. Trong 3.11 sleep cũng không nhận tham số loop.

- **c1** (Python 3.10) Trong Python 3.10, tham số loop của asyncio.sleep đã bị loại bỏ.
  - Đủ căn cứ · [note_e9f00e91bafd7436abe1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.sleep)
- **c2** (Python 3.11) Trong Python 3.11, tham số loop của asyncio.sleep đã bị loại bỏ từ phiên bản 3.10 trước đó.
  - Đủ căn cứ · [ch_6e0316f95bac0be7a603](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.sleep)

**Đề xuất: đúng và đủ.** Nguồn 3.10 ghi tham số loop bị loại bỏ ở 3.10. Nguồn 3.11 nhắc lại chính thay đổi đó ngay dưới chữ ký sleep.

### test09 · B, C

So sánh Python 3.10 và 3.11: asyncio.sleep còn tham số loop không?

Ý chuẩn: Tham số loop đã bị loại bỏ ở 3.10. Trong 3.11 sleep cũng không nhận tham số loop.

- **c1** (Python 3.10) Trong Python 3.10, tham số loop của asyncio.sleep đã bị loại bỏ.
  - Đủ căn cứ · [note_1984dae4046ef146f203](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.sleep)
  - Đủ căn cứ · [note_e9f00e91bafd7436abe1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.sleep)
- **c2** (Python 3.11) Trong Python 3.11, asyncio.sleep không còn tham số loop (đã bị loại bỏ từ phiên bản 3.10).
  - Đủ căn cứ · [note_b576ff1902722134c824](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.sleep)

**Đề xuất: đúng và đủ.** Cả hai nguồn ở vế 3.10 đều nêu việc bỏ loop; nguồn 3.11 xác nhận chữ ký và mốc thay đổi.

### test12 · A

Trong Python 3.11, asyncio.to_thread được thiết kế chủ yếu cho loại tải nào?

Ý chuẩn: Chủ yếu dành cho các thao tác I/O có thể chặn event loop.

- **c1** (Python 3.11) Trong Python 3.11, do GIL, asyncio.to_thread() thường chỉ có thể được sử dụng để làm cho các hàm hướng IO (IO-bound functions) trở thành không chặn (non-blocking).
  - Đủ căn cứ · [ch_fb101e70e2b3986fbb2a](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.to_thread)

**Đề xuất: đúng và đủ.** Đáp án nêu đúng loại tải I/O và có từ “thường”. Đoạn trích nói rõ giới hạn do GIL và mục đích tránh chặn khi chạy hàm I/O.

### test12 · B, C

Trong Python 3.11, asyncio.to_thread được thiết kế chủ yếu cho loại tải nào?

Ý chuẩn: Chủ yếu dành cho các thao tác I/O có thể chặn event loop.

- **c1** (Python 3.11) Do GIL, asyncio.to_thread() thường chỉ được sử dụng để làm cho các hàm IO-bound không bị chặn (non-blocking).
  - Đủ căn cứ · [ch_fb101e70e2b3986fbb2a](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.to_thread)

**Đề xuất: đúng và đủ.** Nêu đúng I/O-bound và giữ điều kiện “thường” liên quan đến GIL. Có thể diễn đạt rõ hơn rằng việc chuyển công việc ra luồng khác giúp event loop tiếp tục chạy.

### test14 · B

Python 3.11: vì sao nên giữ tham chiếu tới task dùng với asyncio.shield?

Ý chuẩn: Event loop chỉ giữ tham chiếu yếu nên task có thể bị thu gom trước khi xong.

- **c1** (Python 3.11) Nên giữ tham chiếu tới task truyền vào asyncio.shield để tránh việc task biến mất giữa chừng trong lúc đang thực thi.
  - Đủ căn cứ · [ch_8f2100d730249f08dc63](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.shield)

**Đề xuất: thiếu ý.** Đoạn được dẫn chứng minh lợi ích giữ tham chiếu để task không biến mất giữa chừng. Câu trả lời thiếu nguyên nhân trong đáp án chuẩn: event loop chỉ giữ tham chiếu yếu.

### test17 · A

Python 3.11: await một coroutine do asyncio.as_completed trả về sẽ lấy kết quả nào?

Ý chuẩn: Lấy kết quả hoàn tất sớm nhất tiếp theo trong số các awaitable còn lại.

- **c1** (Python 3.11) Trong Python 3.11,await một coroutine do asyncio.as_completed trả về sẽ lấy kết quả sớm nhất (earliest_result).
  - Chưa đủ căn cứ · [ch_f89cbea1b8e3b6208554](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.as_completed)

**Đề xuất: thiếu ý.** “Kết quả sớm nhất” thiếu ý “tiếp theo trong các awaitable còn lại”. Đoạn minh họa dùng tên biến earliest_result nhưng không giải thích quy tắc hoàn thành. Đề nghị không tính liên kết này là bằng chứng đủ; đây là mục cần người chấm cân nhắc.

### test17 · B, C

Python 3.11: await một coroutine do asyncio.as_completed trả về sẽ lấy kết quả nào?

Ý chuẩn: Lấy kết quả hoàn tất sớm nhất tiếp theo trong số các awaitable còn lại.

- **c1** (Python 3.11) Trong Python 3.11, await một coroutine do asyncio.as_completed trả về sẽ lấy kết quả sớm nhất tiếp theo từ iterable của các awaitable còn lại.
  - Đủ căn cứ · [ch_b701edf86835cf3218a3](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.as_completed)

**Đề xuất: đúng và đủ.** Đáp án và nguồn cùng nêu kết quả sớm nhất tiếp theo từ các awaitable còn lại.

### test20 · A

Python 3.11: nếu bỏ loop thì asyncio.current_task tìm loop bằng cách nào?

Ý chuẩn: Hàm dùng get_running_loop() để lấy loop hiện tại.

- **c1** (Python 3.11) Trong Python 3.11, nếu tham số loop là None, asyncio.current_task sử dụng get_running_loop() để lấy vòng lặp hiện tại.
  - Đủ căn cứ · [ch_abc41c4034e7d63ac578](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.current_task)

**Đề xuất: đúng và đủ.** Đoạn tài liệu nói rõ khi loop là None thì dùng get_running_loop() để lấy loop hiện tại.

### test22 · B, C

Trong Python 3.10, asyncio.all_tasks trả danh sách hay tập hợp?

Ý chuẩn: Hàm trả một tập hợp các task chưa hoàn tất của loop.

- **c1** (Python 3.10) Trong Python 3.10, asyncio.all_tasks trả về một tập hợp (set) các đối tượng Task chưa hoàn thành.
  - Đủ căn cứ · [ch_d006e394cda680d5dded](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.all_tasks)

**Đề xuất: đúng và đủ.** Nguồn ghi set of not yet finished Task objects; đáp án đúng cả kiểu tập hợp lẫn điều kiện chưa hoàn tất.

### test23 · A

Python 3.11: tập asyncio.all_tasks trả về có bao gồm task đã hoàn tất không?

Ý chuẩn: Tập kết quả chỉ chứa task chưa hoàn tất.

- **c1** (Python 3.11) Trong Python 3.11, asyncio.all_tasks trả về tập hợp các đối tượng Task chưa hoàn thành chạy bởi loop.
  - Đủ căn cứ · [ch_9a4616260e09beeb7d45](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.all_tasks)

**Đề xuất: đúng và đủ.** Nhận định chỉ lấy các Task chưa hoàn thành của loop khớp nguyên ý đoạn nguồn.

### test23 · B, C

Python 3.11: tập asyncio.all_tasks trả về có bao gồm task đã hoàn tất không?

Ý chuẩn: Tập kết quả chỉ chứa task chưa hoàn tất.

- **c1** (Python 3.11) Trong Python 3.11, asyncio.all_tasks trả về một tập hợp các đối tượng Task chưa hoàn tất (not yet finished Task objects).
  - Đủ căn cứ · [ch_9a4616260e09beeb7d45](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.all_tasks)

**Đề xuất: đúng và đủ.** Nhận định chỉ lấy Task chưa hoàn tất được hỗ trợ bởi đoạn tài liệu đúng phiên bản.

Điểm đã duyệt được ghi theo từng run_id trong `review_final.jsonl`. [Gói phiếu và nhật ký](../results/test24_gemini_scored_20261124.zip)
