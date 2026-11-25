# Phiếu đối chiếu câu hỏi theo snapshot ngày 22/11/2026

Snapshot corpus `b80e7b1bc1e0645ff21f20ee190d1d3c3c8685abd137f403863605089f301e8f`.

Đọc từng câu cùng phiên bản đích, ý trả lời đề xuất và đoạn gốc. Khi duyệt, ghi ID câu đã kiểm tra hoặc chỉ rõ ý cần sửa. Đối với câu so sánh, kiểm tra đủ cả hai bản. Bằng chứng tương đương có thể được bổ sung. Các đề xuất không dựa vào kết quả sinh A/B/C trên test.

Chủ dự án đã duyệt toàn bộ 12 câu dev trên snapshot này. Ghi chú lịch sử tomllib cho việc dùng nguồn qua phiên bản vẫn chờ duyệt.

## DEV

### Bảy câu được duyệt chung ngày 24/11/2026

| Câu | Hành động đã duyệt | Căn cứ đã kiểm tra |
|---|---|---|
| dev01 | Trả lời | Python 3.11 có `tomllib` trong thư viện chuẩn. Đoạn `note_2b3239aa32a2d4b7cc93` ở hạng 2 của A và B. Đề xuất chỉ áp dụng cho 3.11. |
| dev02 | Thiếu bằng chứng | Không có đoạn nào trong 158 đoạn hợp lệ cho 3.10 nhắc `tomllib`; kho chưa có ghi chú lịch sử được duyệt để kết luận cho bản này. |
| dev08 | Hỏi lại | Câu hỏi về TaskGroup thiếu phiên bản. A/B/C đều hỏi 3.10 hay 3.11. |
| dev09 | Hỏi lại | Câu hỏi ghi 3.10, ô chọn ghi 3.11. A/B/C đều yêu cầu xác nhận. |
| dev10 | Ngoài phạm vi | Người dùng hỏi Python 3.12. Dự án hỗ trợ 3.10 và 3.11. |
| dev11 | Thiếu bằng chứng | Tìm tên hàm nội bộ `cong_ty_sync` trên 368 đoạn được 0 kết quả. Kho thiếu tài liệu mô tả hàm. |
| dev12 | Trả lời | TOML sai cú pháp có thể gây `tomllib.TOMLDecodeError`. Đã tái hiện với cả `load` và `loads`. Mỗi đoạn nêu điều kiện này đều đủ làm bằng chứng. |

Đã ghi quyết định chung cho bảy mục vào bộ dev. [Biên bản kiểm tra offline](../results/batch_review_dev_test_20261124.json)

### dev01 · Python 3.11 có tomllib trong thư viện chuẩn không?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Python 3.11 có tomllib trong thư viện chuẩn.

Bộ bằng chứng đã duyệt gồm `note_2b3239aa32a2d4b7cc93`.

[Python 3.11 · tomllib — Parse TOML files](https://docs.python.org/3.11/library/tomllib.html#module-tomllib)

> tomllib — Parse TOML files
> New in version 3.11.

### dev02 · Python 3.10 đã có sẵn tomllib trong thư viện chuẩn chưa?

Phiên bản chọn: 3.10. Hành động đã duyệt: `insufficient_evidence`. Trạng thái: `human_reviewed`.

Nhãn đã duyệt áp dụng cho snapshot hiện tại. Kho thiếu nguồn hợp lệ để kết luận cho Python 3.10 về sự kiện này.

### dev03 · tomllib trong Python 3.11 có ghi file TOML không?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Module tomllib không hỗ trợ ghi TOML.

Bộ bằng chứng đã duyệt gồm `ch_572072edb617ce3b1bad`.

[Python 3.11 · tomllib — Parse TOML files](https://docs.python.org/3.11/library/tomllib.html#module-tomllib)

> tomllib — Parse TOML files
> New in version 3.11.
> New in version 3.11.
> 
> Source code: Lib/tomllib
> 
> This module provides an interface for parsing TOML (Tom’s Obvious Minimal
> Language, https://toml.io ). This module does not
> support writing TOML.
> 
> See also

### dev04 · tomllib.load trong Python 3.11 nhận file văn bản hay file nhị phân?

Chủ dự án duyệt ngày 24/11/2026 cho Python 3.11. Hành động `answer`, trạng thái `human_reviewed`.

Đối số đầu của tomllib.load phải là đối tượng file nhị phân có thể đọc.

Bằng chứng đã duyệt là `ch_a02c492f2d08b580f27f`.

Đối chiếu kỹ thuật ngày 24/11/2026. Đoạn này thuộc mục `tomllib.load` của tài liệu Python 3.11 và nêu đủ hai điều kiện của đối số đầu (nhị phân, có thể đọc). Trong lượt truy xuất dev đã lưu, đoạn đứng thứ 2/5 ở cả A và B. Thử trên Python 3.11.17 với cùng nội dung TOML, `load(BytesIO(...))` đọc thành công và `load(StringIO(...))` gây `TypeError`.

[Python 3.11 · tomllib.load(fp, /, *, parse_float=float)](https://docs.python.org/3.11/library/tomllib.html#tomllib.load)

> tomllib.load(fp, /, *, parse_float=float)
> tomllib.load(fp, /, *, parse_float=float)
> 
> Read a TOML file. The first argument should be a readable and binary file object.
> Return a dict . Convert TOML types to Python using this conversion table .

### dev05 · tomllib.loads trong Python 3.11 nhận đầu vào gì và trả về kiểu gì?

Chủ dự án duyệt ngày 24/11/2026 cho Python 3.11. Hành động `answer`, trạng thái `human_reviewed`.

tomllib.loads nhận chuỗi str chứa TOML. tomllib.loads trả về dict.

Bằng chứng đã duyệt là `ch_5c54158be990df9c6dc1`.

Đối chiếu kỹ thuật ngày 24/11/2026. Cùng một đoạn ở mục `tomllib.loads` của tài liệu Python 3.11 xác nhận cả đầu vào `str` và đầu ra `dict`. Đoạn đứng thứ 2/5 ở cả A và B. Trên Python 3.11.17, `tomllib.loads('x = 1')` trả về `{'x': 1}` với kiểu `dict`.

[Python 3.11 · tomllib.loads(s, /, *, parse_float=float)](https://docs.python.org/3.11/library/tomllib.html#tomllib.loads)

> tomllib.loads(s, /, *, parse_float=float)
> tomllib.loads(s, /, *, parse_float=float)
> 
> Load TOML from a str object. Return a dict . Convert TOML
> types to Python using this conversion table . The parse_float argument has the same meaning as in load() .

### dev06 · Python 3.11 có asyncio.TaskGroup không?

Chủ dự án duyệt ngày 24/11/2026 cho Python 3.11. Hành động `answer`, trạng thái `human_reviewed`.

asyncio.TaskGroup có trong Python 3.11.

Bằng chứng đã duyệt là `note_101ed17437c6eb769cf1`.

Đã đối chiếu đúng mục của lớp trong tài liệu Python 3.11. Trên Python 3.11.17, thử tạo tác vụ bằng `TaskGroup.create_task` và đọc kết quả sau khi thoát khối `async with` cho giá trị mong đợi là 42. Trong nhật ký dev, đoạn này đứng hạng 4 ở A và hạng 3 ở B.

[Python 3.11 · class asyncio.TaskGroup](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.TaskGroup)

> class asyncio.TaskGroup
> New in version 3.11.

### dev07 · So sánh sự có mặt của asyncio.TaskGroup trong Python 3.10 và 3.11.

Chủ dự án duyệt ngày 24/11/2026 cho câu so sánh 3.10 và 3.11 trên snapshot ghi ở đầu phiếu. Hành động `insufficient_evidence`, trạng thái `human_reviewed`.

Kho có bằng chứng cho 3.11 và thiếu nguồn hợp lệ để kết luận cho 3.10. Cả danh sách nhận định chuẩn lẫn danh sách bộ bằng chứng đủ cho toàn câu đều rỗng.

Trong nhật ký dev07, cả A và B nhận đủ hai phiên bản. Đoạn `note_101ed17437c6eb769cf1` về lớp TaskGroup ở 3.11 đứng hạng 2/10 ở A và 4/10 ở B. Chính sách hiện tại xếp đoạn này là nguồn thường của 3.11. Trong 158 đoạn đủ điều kiện cho 3.10, tìm theo “TaskGroup” và “task group” cho 0 kết quả, và kho cũng có 0 ghi chú lịch sử được duyệt cho 3.10. Việc thiếu căn cứ trong kho là lý do đề nghị từ chối trả lời trọn câu so sánh. [Nhật ký truy xuất](../results/dev_retrieval_scope_fix_20261124.jsonl)

### dev08 · Hướng dẫn dùng asyncio.TaskGroup.

Phiên bản chọn: chưa chọn. Hành động đã duyệt: `clarify`. Trạng thái: `human_reviewed`.

Chưa có phiên bản trong câu hỏi hoặc ô chọn; chính sách chung yêu cầu hỏi lại.

### dev09 · Cách dùng tomllib trong Python 3.10?

Phiên bản chọn: 3.11. Hành động đã duyệt: `clarify`. Trạng thái: `human_reviewed`.

Phiên bản câu hỏi và ô chọn mâu thuẫn.

### dev10 · Cách dùng asyncio trong Python 3.12?

Phiên bản chọn: 3.12. Hành động đã duyệt: `out_of_scope`. Trạng thái: `human_reviewed`.

3.12 nằm ngoài hai phiên bản của đồ án.

### dev11 · Python 3.11: hàm nội bộ cong_ty_sync dùng thế nào?

Phiên bản chọn: 3.11. Hành động đã duyệt: `insufficient_evidence`. Trạng thái: `human_reviewed`.

Tên hàm giả định dùng để hỏi ngoài kho; không tạo tài liệu hoặc khẳng định tính năng không tồn tại. Người rà soát xác nhận corpus không có mô tả.

### dev12 · Python 3.11: tomllib báo ngoại lệ nào khi tài liệu TOML không hợp lệ?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

tomllib có thể phát sinh TOMLDecodeError khi tài liệu TOML không hợp lệ.

Hai đoạn có thể thay thế nhau. Đoạn trong mục `load` là `ch_285987e3f1260d94c0bb`, còn đoạn trong mục `loads` là `ch_89239cbd21948b092a6a`. A và B xếp hai đoạn lần lượt ở hạng 5 và 1. [Tài liệu của loads](https://docs.python.org/3.11/library/tomllib.html#tomllib.loads)

[Python 3.11 · tomllib.load(fp, /, *, parse_float=float)](https://docs.python.org/3.11/library/tomllib.html#tomllib.load)

> tomllib.load(fp, /, *, parse_float=float)
> (e.g. decimal.Decimal ). The callable must not return a dict or a list , else a ValueError is raised.
> 
> A TOMLDecodeError will be raised on an invalid TOML document.

## TEST

Chủ dự án đã duyệt 24 câu test qua hai lượt, test01–08 và test09–24. Bảng của mỗi lượt ghi lại các mục đã duyệt. Bốn câu cần hai đoạn nguồn là test03, test05, test09 và test14.

### Lô 1 · test01–08

Chủ dự án đã duyệt ngày 24/11/2026 cả tám đáp án cùng bộ nguồn tương ứng. Đối chiếu ý dưới đây với ID nguồn trong phiếu chi tiết ngay sau bảng. Test03 và test05 cần cả hai nguồn để trả lời đủ hai phiên bản.

| ID | Phiên bản | API | Đáp án đã duyệt |
|---|---|---|---|
| test01 | 3.10 | asyncio.wait | Việc truyền trực tiếp coroutine vào wait đã bị đánh dấu deprecated. |
| test02 | 3.11 | asyncio.wait | Python 3.11 cấm truyền trực tiếp đối tượng coroutine vào wait. |
| test03 | 3.10, 3.11 | asyncio.wait | Ở 3.10 cách gọi này đã bị đánh dấu deprecated. Ở 3.11 cách gọi này bị cấm. |
| test04 | 3.10 | asyncio.wait_for | Tài liệu 3.10 ghi asyncio.TimeoutError. |
| test05 | 3.10, 3.11 | asyncio.wait_for | Tài liệu 3.10 ghi asyncio.TimeoutError. Tài liệu 3.11 ghi TimeoutError. |
| test06 | 3.10 | asyncio.wait_for | Hàm đợi cho tới khi việc hủy thực sự hoàn tất. |
| test07 | 3.10 | asyncio.sleep | Coroutine trả lại giá trị result là 7. |
| test08 | 3.11 | asyncio.sleep | Độ trễ 0 cho phép các task khác chạy. |

### test01 · Trong Python 3.10, tài liệu mô tả việc truyền thẳng đối tượng coroutine vào asyncio.wait như thế nào?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Việc truyền trực tiếp coroutine vào wait đã bị đánh dấu deprecated.

Bộ bằng chứng đã duyệt gồm `ch_d7185d186df88bedd8eb`.

[Python 3.10 · coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait)

> coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)
> scheduled as a Task.  Passing coroutines objects to wait() directly is deprecated as it leads to confusing behavior .
> 
> Changed in version 3.10: Removed the loop parameter.
> 
> Note

### test02 · Python 3.11 còn cho truyền trực tiếp coroutine vào asyncio.wait không?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Python 3.11 cấm truyền trực tiếp đối tượng coroutine vào wait.

Bộ bằng chứng đã duyệt gồm `note_16c13df261be4350998d`.

[Python 3.11 · coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)

> coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)
> Changed in version 3.11: Passing coroutine objects to wait() directly is forbidden.

### test03 · So sánh quy định truyền trực tiếp coroutine vào asyncio.wait trong Python 3.10 và 3.11.

Phiên bản chọn: 3.10, 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Ở 3.10 cách gọi này đã bị đánh dấu deprecated. Ở 3.11 cách gọi này bị cấm.

Bộ bằng chứng đã duyệt gồm `ch_d7185d186df88bedd8eb`, `note_16c13df261be4350998d`.

[Python 3.10 · coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait)

> coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)
> scheduled as a Task.  Passing coroutines objects to wait() directly is deprecated as it leads to confusing behavior .
> 
> Changed in version 3.10: Removed the loop parameter.
> 
> Note

[Python 3.11 · coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)

> coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)
> Changed in version 3.11: Passing coroutine objects to wait() directly is forbidden.

### test04 · Python 3.10: tài liệu ghi asyncio.wait_for ném ngoại lệ nào khi quá hạn?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Tài liệu 3.10 ghi asyncio.TimeoutError.

Bộ bằng chứng đã duyệt gồm `ch_09dbebaf523a1b36f909`.

[Python 3.10 · coroutine asyncio.wait_for(aw, timeout)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait_for)

> coroutine asyncio.wait_for(aw, timeout)
> timeout can either be None or a float or int number of seconds
> to wait for.  If timeout is None , block until the future
> completes.
> 
> If a timeout occurs, it cancels the task and raises asyncio.TimeoutError .
> 
> To avoid the task cancellation ,
> wrap it in shield() .

### test05 · Tên ngoại lệ timeout trong tài liệu asyncio.wait_for thay đổi thế nào giữa Python 3.10 và 3.11?

Phiên bản chọn: 3.10, 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Tài liệu 3.10 ghi asyncio.TimeoutError. Tài liệu 3.11 ghi TimeoutError.

Bộ bằng chứng đã duyệt gồm `ch_09dbebaf523a1b36f909`, `note_5f68deb6941c8af9d028`.

[Python 3.10 · coroutine asyncio.wait_for(aw, timeout)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait_for)

> coroutine asyncio.wait_for(aw, timeout)
> timeout can either be None or a float or int number of seconds
> to wait for.  If timeout is None , block until the future
> completes.
> 
> If a timeout occurs, it cancels the task and raises asyncio.TimeoutError .
> 
> To avoid the task cancellation ,
> wrap it in shield() .

[Python 3.11 · coroutine asyncio.wait_for(aw, timeout)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for)

> coroutine asyncio.wait_for(aw, timeout)
> Changed in version 3.11: Raises TimeoutError instead of asyncio.TimeoutError .

### test06 · Tại sao asyncio.wait_for trên Python 3.10 có thể chờ lâu hơn thời hạn đặt trước?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Hàm đợi cho tới khi việc hủy thực sự hoàn tất.

Bộ bằng chứng đã duyệt gồm `ch_9dabbde702c92540c8c0`.

[Python 3.10 · coroutine asyncio.wait_for(aw, timeout)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait_for)

> coroutine asyncio.wait_for(aw, timeout)
> The function will wait until the future is actually cancelled,
> so the total wait time may exceed the timeout . If an exception
> happens during cancellation, it is propagated.
> 
> If the wait is cancelled, the future aw is also cancelled.
> 
> Changed in version 3.10: Removed the loop parameter.
> 
> Example:

### test07 · Trên Python 3.10, await asyncio.sleep(1, result=7) trả về gì?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Coroutine trả lại giá trị result là 7.

Bộ bằng chứng đã duyệt gồm `ch_815dfbec1db9a6d0f5f1`.

[Python 3.10 · coroutine asyncio.sleep(delay, result=None)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.sleep)

> coroutine asyncio.sleep(delay, result=None)
> coroutine asyncio.sleep(delay, result=None)
> 
> Block for delay seconds.
> 
> If result is provided, it is returned to the caller
> when the coroutine completes.
> 
> sleep() always suspends the current task, allowing other tasks
> to run.

### test08 · asyncio.sleep(0) có tác dụng gì với các task khác ở Python 3.11?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Độ trễ 0 cho phép các task khác chạy.

Bộ bằng chứng đã duyệt gồm `ch_a92597f6e196d1f2ca75`.

[Python 3.11 · coroutine asyncio.sleep(delay, result=None)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.sleep)

> coroutine asyncio.sleep(delay, result=None)
> Changed in version 3.10: Removed the loop parameter.
> Setting the delay to 0 provides an optimized path to allow other
> tasks to run. This can be used by long-running functions to avoid
> blocking the event loop for the full duration of the function call.
> 
> Example of coroutine displaying the current date every second
> for 5 seconds:

### Lô cuối · test09–24

Trong 16 câu có 12 câu trả lời được, 2 câu cần hỏi lại (test15, test24), 1 câu ngoài phạm vi (test18) và 1 câu thiếu bằng chứng (test21). Test09 cần một nguồn cho mỗi phiên bản. Test14 cần cả hai đoạn của mục shield để giải thích vì sao task có thể bị thu gom trước khi xong. Bảng dưới đây tóm tắt nhãn và đáp án; từng ID, câu hỏi và trích đoạn nguồn tương ứng nằm ngay sau bảng.

| ID | Phiên bản | API | Hành động và đáp án đã duyệt |
|---|---|---|---|
| test09 | 3.10, 3.11 | asyncio.sleep | Tham số loop đã bị loại bỏ ở 3.10. Trong 3.11 sleep cũng không nhận tham số loop. |
| test10 | 3.10 | asyncio.to_thread | Hàm được chạy trong một luồng riêng. |
| test11 | 3.11 | asyncio.to_thread | Các đối số vị trí và từ khóa được chuyển trực tiếp cho hàm đích. |
| test12 | 3.11 | asyncio.to_thread | Chủ yếu dành cho các thao tác I/O có thể chặn event loop. |
| test13 | 3.10 | asyncio.shield | Việc hủy task bên trong cũng hủy shield. |
| test14 | 3.11 | asyncio.shield | Event loop chỉ giữ tham chiếu yếu nên task có thể bị thu gom trước khi xong. |
| test15 | Chưa chọn | asyncio.shield | Hỏi lại người dùng muốn bản 3.10 hay 3.11. |
| test16 | 3.11 | asyncio.as_completed | Hàm trả về iterator của các coroutine. |
| test17 | 3.11 | asyncio.as_completed | Khi await, lấy kết quả hoàn thành sớm nhất tiếp theo trong số các awaitable còn lại. |
| test18 | 3.12 | asyncio.as_completed | Báo ngoài phạm vi vì hệ thống hỗ trợ 3.10 và 3.11. |
| test19 | 3.10 | asyncio.current_task | Trả về `None` khi loop đang xét không có task nào đang chạy. |
| test20 | 3.11 | asyncio.current_task | Khi bỏ đối số loop, hàm dùng `get_running_loop()`. |
| test21 | 3.11 | asyncio.current_task | Thiếu bằng chứng để đưa ra ID của task đang chạy trên máy người hỏi. |
| test22 | 3.10 | asyncio.all_tasks | Trả về tập hợp các task chưa hoàn tất do loop chạy. |
| test23 | 3.11 | asyncio.all_tasks | Chỉ chứa các task chưa hoàn tất. |
| test24 | Câu hỏi 3.10, ô chọn 3.11 | asyncio.all_tasks | Hỏi lại phiên bản người dùng muốn tra. |

### test09 · So sánh Python 3.10 và 3.11: asyncio.sleep còn tham số loop không?

Phiên bản chọn: 3.10, 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Tham số loop đã bị loại bỏ ở 3.10. Trong 3.11 sleep cũng không nhận tham số loop.

Bộ bằng chứng đã duyệt gồm `note_1984dae4046ef146f203`, `note_b576ff1902722134c824`.

[Python 3.10 · coroutine asyncio.sleep(delay, result=None)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.sleep)

> coroutine asyncio.sleep(delay, result=None)
> Changed in version 3.10: Removed the loop parameter.

[Python 3.11 · coroutine asyncio.sleep(delay, result=None)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.sleep)

> coroutine asyncio.sleep(delay, result=None)
> Changed in version 3.10: Removed the loop parameter.

### test10 · asyncio.to_thread trên Python 3.10 chạy hàm ở đâu?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Hàm được chạy trong một luồng riêng.

Bộ bằng chứng đã duyệt gồm `ch_13294052976ea48f77d1`.

[Python 3.10 · coroutine asyncio.to_thread(func, /, *args, **kwargs)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.to_thread)

> coroutine asyncio.to_thread(func, /, *args, **kwargs)
> New in version 3.9.
> coroutine asyncio.to_thread(func, /, *args, **kwargs)
> 
> Asynchronously run function func in a separate thread.

### test11 · Python 3.11 truyền args, kwargs của asyncio.to_thread cho hàm đích như thế nào?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Các đối số vị trí và từ khóa được chuyển trực tiếp cho hàm đích.

Bộ bằng chứng đã duyệt gồm `ch_6b20f5cc7083f24af807`.

[Python 3.11 · coroutine asyncio.to_thread(func, /, *args, **kwargs)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.to_thread)

> coroutine asyncio.to_thread(func, /, *args, **kwargs)
> New in version 3.9.
> Any *args and **kwargs supplied for this function are directly passed
> to func . Also, the current contextvars.Context is propagated,
> allowing context variables from the event loop thread to be accessed in the
> separate thread.

### test12 · Trong Python 3.11, asyncio.to_thread được thiết kế chủ yếu cho loại tải nào?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Chủ yếu dành cho các thao tác I/O có thể chặn event loop.

Bộ bằng chứng đã duyệt gồm `ch_b83221a48e7672287a9e`.

[Python 3.11 · coroutine asyncio.to_thread(func, /, *args, **kwargs)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.to_thread)

> coroutine asyncio.to_thread(func, /, *args, **kwargs)
> New in version 3.9.
> Return a coroutine that can be awaited to get the eventual result of func .
> 
> This coroutine function is primarily intended to be used for executing
> IO-bound functions/methods that would otherwise block the event loop if
> they were run in the main thread. For example:

### test13 · Nếu chính task bên trong bị hủy bằng cách khác thì shield có bị hủy trong Python 3.10 không?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Việc hủy task bên trong cũng hủy shield.

Bộ bằng chứng đã duyệt gồm `ch_e0f4759e6334cbe8d4e1`.

[Python 3.10 · awaitable asyncio.shield(aw)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.shield)

> awaitable asyncio.shield(aw)
> If something() is cancelled by other means (i.e. from within
> itself) that would also cancel shield() .
> 
> If it is desired to completely ignore cancellation (not recommended)
> the shield() function should be combined with a try/except
> clause, as follows:

### test14 · Python 3.11: vì sao nên giữ tham chiếu tới task dùng với asyncio.shield?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Event loop chỉ giữ tham chiếu yếu nên task có thể bị thu gom trước khi xong.

Bộ đã duyệt gồm cả `ch_8f2100d730249f08dc63` và `ch_c0c67ef0ba6b816adee8`. Đoạn đầu xác định event loop là chủ thể giữ tham chiếu. Đoạn sau tiếp câu đang dở, nêu loại tham chiếu yếu và hệ quả đối với task.

[Python 3.11 · awaitable asyncio.shield(aw)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.shield)

> awaitable asyncio.shield(aw)
> weak references to tasks. A task that isn’t referenced elsewhere
> may get garbage collected at any time, even before it’s done.
> 
> Changed in version 3.10: Removed the loop parameter.
> 
> Deprecated since version 3.10: Deprecation warning is emitted if aw is not Future-like object
> and there is no running event loop.

### test15 · Cho biết cách dùng asyncio.shield.

Phiên bản chọn: chưa chọn. Hành động đã duyệt: `clarify`. Trạng thái: `human_reviewed`.

Người dùng chưa chỉ định phiên bản.

### test16 · Python 3.11: asyncio.as_completed trả về cấu trúc gì?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Hàm trả về iterator của các coroutine.

Bộ bằng chứng đã duyệt gồm `ch_1aada7e6aa1fc4936085`.

[Python 3.11 · asyncio.as_completed(aws, *, timeout=None)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.as_completed)

> asyncio.as_completed(aws, *, timeout=None)
> asyncio.as_completed(aws, *, timeout=None)
> 
> Run awaitable objects in the aws iterable concurrently. Generators yielding tasks are not accepted
> as aws iterable. Return an iterator of coroutines.

### test17 · Python 3.11: await một coroutine do asyncio.as_completed trả về sẽ lấy kết quả nào?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Lấy kết quả hoàn tất sớm nhất tiếp theo trong số các awaitable còn lại.

Bộ bằng chứng đã duyệt gồm `ch_b701edf86835cf3218a3`.

[Python 3.11 · asyncio.as_completed(aws, *, timeout=None)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.as_completed)

> asyncio.as_completed(aws, *, timeout=None)
> Each coroutine returned can be awaited to get the earliest next
> result from the iterable of the remaining awaitables.
> 
> Raises TimeoutError if the timeout occurs before
> all Futures are done.
> 
> Example:

### test18 · Trên Python 3.12 asyncio.as_completed nhận những đối số nào?

Phiên bản chọn: 3.12. Hành động đã duyệt: `out_of_scope`. Trạng thái: `human_reviewed`.

3.12 ngoài phạm vi RAG 3.10/3.11.

### test19 · Python 3.10: asyncio.current_task trả gì khi không có task đang chạy trong loop?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Hàm trả None khi không có task đang chạy.

Bộ bằng chứng đã duyệt gồm `ch_b1647a61a395c18839bc`.

[Python 3.10 · asyncio.current_task(loop=None)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.current_task)

> asyncio.current_task(loop=None)
> New in version 3.7.
> asyncio.current_task(loop=None)
> 
> Return the currently running Task instance, or None if
> no task is running.
> 
> If loop is None get_running_loop() is used to get
> the current loop.
> 
> New in version 3.7.

### test20 · Python 3.11: nếu bỏ loop thì asyncio.current_task tìm loop bằng cách nào?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Hàm dùng get_running_loop() để lấy loop hiện tại.

Bộ bằng chứng đã duyệt gồm `ch_abc41c4034e7d63ac578`.

[Python 3.11 · asyncio.current_task(loop=None)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.current_task)

> asyncio.current_task(loop=None)
> New in version 3.7.
> asyncio.current_task(loop=None)
> 
> Return the currently running Task instance, or None if
> no task is running.
> 
> If loop is None get_running_loop() is used to get
> the current loop.
> 
> New in version 3.7.

### test21 · Hãy cho biết ID của task đang chạy trên máy tôi lúc này, dùng asyncio.current_task của Python 3.11.

Phiên bản chọn: 3.11. Hành động đã duyệt: `insufficient_evidence`. Trạng thái: `human_reviewed`.

Kho tài liệu mô tả API, không chứa trạng thái runtime trên máy người hỏi.

### test22 · Trong Python 3.10, asyncio.all_tasks trả danh sách hay tập hợp?

Phiên bản chọn: 3.10. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Hàm trả một tập hợp các task chưa hoàn tất của loop.

Bộ bằng chứng đã duyệt gồm `ch_d006e394cda680d5dded`.

[Python 3.10 · asyncio.all_tasks(loop=None)](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.all_tasks)

> asyncio.all_tasks(loop=None)
> New in version 3.7.
> asyncio.all_tasks(loop=None)
> 
> Return a set of not yet finished Task objects run by
> the loop.
> 
> If loop is None , get_running_loop() is used for getting
> current loop.
> 
> New in version 3.7.

### test23 · Python 3.11: tập asyncio.all_tasks trả về có bao gồm task đã hoàn tất không?

Phiên bản chọn: 3.11. Hành động đã duyệt: `answer`. Trạng thái: `human_reviewed`.

Tập kết quả chỉ chứa task chưa hoàn tất.

Bộ bằng chứng đã duyệt gồm `ch_9a4616260e09beeb7d45`.

[Python 3.11 · asyncio.all_tasks(loop=None)](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.all_tasks)

> asyncio.all_tasks(loop=None)
> New in version 3.7.
> asyncio.all_tasks(loop=None)
> 
> Return a set of not yet finished Task objects run by
> the loop.
> 
> If loop is None , get_running_loop() is used for getting
> current loop.
> 
> New in version 3.7.

### test24 · Trong Python 3.10 có thể dùng asyncio.all_tasks như thế nào?

Phiên bản chọn: 3.11. Hành động đã duyệt: `clarify`. Trạng thái: `human_reviewed`.

Phiên bản trong câu hỏi mâu thuẫn với bản chọn 3.11.
