# Phiếu duyệt câu hỏi khác biệt Python 3.10 và 3.11

Bản đề xuất gồm 36 câu về 12 sự kiện thay đổi, chia 12 dev và 24 test theo cả họ module. Người duyệt kiểm tra từng ý, phạm vi phiên bản và nguồn; quyết định trong phiếu JSON mới là dữ liệu duyệt.

Chưa chạy A/B/C trên bộ này và chưa có gold được người duyệt xác nhận. Một số API, đặc biệt asyncio, đã xuất hiện trong thí nghiệm trước; không xem bộ này là benchmark độc lập. Các biến thể của cùng sự kiện không phải mẫu độc lập.

## Cách duyệt

1. Mở nguồn ở từng phiên bản. Kiểm tra các khoảng văn bản và ID trong source_reviews.json.
2. Điền question_reviews.jsonl: decision = approve hoặc revise/reject; bốn trường kiểm tra nguồn, đủ ý, phạm vi phiên bản và hành động hiện tại; ghi tên, ngày thật và corrections khi cần.
3. Với history_reviews.json, chỉ approve ghi chú đã kiểm tra chủ thể và mốc thay đổi; chọn history_targets trong các bản đã kiểm tra. Để trống khi chưa duyệt. Không sao chép mù proposed_scope thành phạm vi được phép.
4. Sau duyệt, cập nhật nhãn trên một bản dữ liệu mới rồi mới đóng băng và chạy A/B/C. Các reference sau duyệt lịch sử ở đây chưa phải gold sẵn chạy. Lệnh validate --require-review kiểm tra đủ 36 phiếu câu hỏi và 5 ghi chú bắt buộc; 7 ghi chú còn lại là nguồn lịch sử thay thế tùy chọn.

Khi duyệt thật, đặt review_status = human_reviewed, human_reviewed = true, ghi reviewer và reviewed_at (ngày thực tế theo ISO 8601). Các trường source_checked, answer_complete, version_scope_correct, current_action_correct trong phiếu câu hỏi đều cần true. Nếu còn ý phải sửa, chọn revise và ghi corrections; chưa đổi trạng thái thành đã duyệt.

Cấu hình hiện tại chưa có history_note được duyệt. Có 26 câu đủ nguồn thường và 10 câu cần từ chối do thiếu nguồn lịch sử hợp lệ. Sau khi duyệt đúng 5 ghi chú cần thiết, cả 36 câu mới có thể có nhãn answer trong một snapshot mới. Không đổi nhãn theo đầu ra Gemini.

Lưu ý: việc thiếu anchor 3.10 không chứng minh API chưa có. Kết luận chưa có ở 3.10 dựa vào ghi chú New in version 3.11 với đúng chủ thể. math.pow cũng cần ghi chú ghi rõ hành vi trước đó, vì điều kiện đối số hữu hạn của mô tả 3.10 không áp dụng cho -inf.

## Danh mục sự kiện

| API | Split | Python 3.10 | Python 3.11 |
|---|---|---|---|
| asyncio.wait | dev | Vẫn nhận coroutine object và tự lập lịch thành Task; cách truyền trực tiếp này đã bị deprecated. | Cấm truyền trực tiếp coroutine object vào asyncio.wait; truyền Future hoặc Task. |
| asyncio.wait_for | dev | Hủy task đang chờ và gây asyncio.TimeoutError khi hết timeout. | Hủy task đang chờ và gây TimeoutError khi hết timeout; tên ngoại lệ được tài liệu đổi từ asyncio.TimeoutError. |
| random.sample | dev | Vẫn nhận set trực tiếp nhưng cách dùng set đã bị deprecated; nên chuyển thành list hoặc tuple. | population phải là sequence; không còn tự chuyển set thành list. |
| random.shuffle | dev | Có tham số random tùy chọn nhận hàm không đối số trả float trong [0.0, 1.0); tham số này đã bị deprecated. | Tham số random tùy chọn đã bị loại bỏ trong Python 3.11. |
| datetime.date.fromisoformat | test | Chỉ hỗ trợ định dạng YYYY-MM-DD; dạng cơ bản '20191204' không thuộc định dạng được hỗ trợ. | Đã mở rộng phạm vi ISO 8601; nhận '20191204' và trả date(2019, 12, 4). |
| datetime.datetime.fromisoformat | test | Chỉ hỗ trợ các định dạng do date.isoformat() và datetime.isoformat() xuất ra; không phải bộ phân tích ISO 8601 tùy ý. | Không còn chỉ giới hạn ở đầu ra isoformat(); nhận phạm vi ISO 8601 rộng hơn nhưng vẫn có các ngoại lệ được tài liệu liệt kê. |
| sqlite3.threadsafety | test | Giá trị được đặt cứng bằng 1 theo tài liệu Python 3.10. | Giá trị được xác định động theo chế độ threading mặc định khi thư viện SQLite nền được biên dịch; không còn đặt cứng bằng 1. |
| math.pow | test | Cả hai trường hợp gây ValueError trong Python 3.10. | Cả hai trường hợp trả inf thay vì gây ValueError từ Python 3.11. |
| enum.StrEnum | test | Chưa có enum.StrEnum trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11. | Có enum.StrEnum từ Python 3.11; thành viên cũng là chuỗi và dùng được ở phần lớn nơi dùng str. |
| contextlib.chdir | test | Chưa có contextlib.chdir trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11. | Có contextlib.chdir từ Python 3.11; đổi thư mục làm việc khi vào context và khôi phục thư mục cũ khi thoát. |
| typing.Self | test | Chưa có typing.Self trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11. | Có typing.Self từ Python 3.11; là kiểu đặc biệt biểu diễn lớp đang bao chứa. |
| math.cbrt | test | Chưa có math.cbrt trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11. | Có math.cbrt từ Python 3.11; trả căn bậc ba của x. |

## Câu hỏi và đáp án đề xuất

### diff_asyncio_wait_310

Python 3.10: asyncio.wait có cho truyền trực tiếp coroutine object vào aws không, và trạng thái hỗ trợ là gì?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Vẫn nhận coroutine object và tự lập lịch thành Task; cách truyền trực tiếp này đã bị deprecated.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait) · [Tài liệu 2](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)

Bộ ID hiện tại: ch_799bcce935c88c70fbe8, ch_d7185d186df88bedd8eb

Điểm cần kiểm tra: Không đồng nhất deprecated ở 3.10 với đã bị cấm. Ghi chú lịch sử chỉ chứng minh mốc thay đổi, không thay mọi điều kiện sử dụng wait.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_asyncio_wait_311

Python 3.11: asyncio.wait có cho truyền trực tiếp coroutine object vào aws không, và trạng thái hỗ trợ là gì?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Cấm truyền trực tiếp coroutine object vào asyncio.wait; truyền Future hoặc Task.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)

Bộ ID hiện tại: ch_9d1d98f82de76e323f85, ch_fe3faaaadee48956a755

Điểm cần kiểm tra: Không đồng nhất deprecated ở 3.10 với đã bị cấm. Ghi chú lịch sử chỉ chứng minh mốc thay đổi, không thay mọi điều kiện sử dụng wait.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_asyncio_wait_compare

So sánh Python 3.10 và 3.11: asyncio.wait có cho truyền trực tiếp coroutine object vào aws không, và trạng thái hỗ trợ là gì? Nêu riêng từng phiên bản.

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Vẫn nhận coroutine object và tự lập lịch thành Task; cách truyền trực tiếp này đã bị deprecated.
- Python 3.11: Cấm truyền trực tiếp coroutine object vào asyncio.wait; truyền Future hoặc Task.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait) · [Tài liệu 2](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait)

Bộ ID hiện tại: ch_799bcce935c88c70fbe8, ch_9d1d98f82de76e323f85, ch_d7185d186df88bedd8eb, ch_fe3faaaadee48956a755

Điểm cần kiểm tra: Không đồng nhất deprecated ở 3.10 với đã bị cấm. Ghi chú lịch sử chỉ chứng minh mốc thay đổi, không thay mọi điều kiện sử dụng wait.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_asyncio_wait_for_310

Python 3.10: asyncio.wait_for khi hết timeout, tài liệu nêu tên ngoại lệ nào và xử lý task đang chờ ra sao?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Hủy task đang chờ và gây asyncio.TimeoutError khi hết timeout.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait_for) · [Tài liệu 2](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for)

Bộ ID hiện tại: ch_09dbebaf523a1b36f909

Điểm cần kiểm tra: Không chấm sai chỉ vì đáp án nói asyncio.TimeoutError ở 3.11 vẫn là bí danh tương thích, nếu nêu rõ TimeoutError. Ghi chú đổi ngoại lệ không chứng minh cơ chế hủy task; ý này cần nguồn thường đúng bản.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_asyncio_wait_for_311

Python 3.11: asyncio.wait_for khi hết timeout, tài liệu nêu tên ngoại lệ nào và xử lý task đang chờ ra sao?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Hủy task đang chờ và gây TimeoutError khi hết timeout; tên ngoại lệ được tài liệu đổi từ asyncio.TimeoutError.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for)

Bộ ID hiện tại: ch_3a5f0bc7f76ed3a4ef67, ch_e685324cfdcfae1249b4

Nguồn bổ sung để phân xử cách diễn đạt tương đương: [Bí danh ngoại lệ](https://docs.python.org/3.11/library/asyncio-exceptions.html#asyncio.TimeoutError).

Điểm cần kiểm tra: Không chấm sai chỉ vì đáp án nói asyncio.TimeoutError ở 3.11 vẫn là bí danh tương thích, nếu nêu rõ TimeoutError. Ghi chú đổi ngoại lệ không chứng minh cơ chế hủy task; ý này cần nguồn thường đúng bản.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_asyncio_wait_for_compare

So sánh Python 3.10 và 3.11: asyncio.wait_for khi hết timeout, tài liệu nêu tên ngoại lệ nào và xử lý task đang chờ ra sao? Nêu riêng từng phiên bản.

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Hủy task đang chờ và gây asyncio.TimeoutError khi hết timeout.
- Python 3.11: Hủy task đang chờ và gây TimeoutError khi hết timeout; tên ngoại lệ được tài liệu đổi từ asyncio.TimeoutError.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait_for) · [Tài liệu 2](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for)

Bộ ID hiện tại: ch_09dbebaf523a1b36f909, ch_3a5f0bc7f76ed3a4ef67, ch_e685324cfdcfae1249b4

Nguồn bổ sung để phân xử cách diễn đạt tương đương: [Bí danh ngoại lệ](https://docs.python.org/3.11/library/asyncio-exceptions.html#asyncio.TimeoutError).

Điểm cần kiểm tra: Không chấm sai chỉ vì đáp án nói asyncio.TimeoutError ở 3.11 vẫn là bí danh tương thích, nếu nêu rõ TimeoutError. Ghi chú đổi ngoại lệ không chứng minh cơ chế hủy task; ý này cần nguồn thường đúng bản.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_random_sample_310

Python 3.10: random.sample còn nhận population là set trực tiếp không, hay bắt buộc phải là sequence?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Vẫn nhận set trực tiếp nhưng cách dùng set đã bị deprecated; nên chuyển thành list hoặc tuple.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/random.html#random.sample) · [Tài liệu 2](https://docs.python.org/3.11/library/random.html#random.sample)

Bộ ID hiện tại: ch_1719a25acac20e07fbfb, ch_f0dbe830b10d00d52dd5

Điểm cần kiểm tra: Không suy luận rằng mọi iterable đều được nhận. Không dùng thay đổi này để gán ValueError hoặc loại lỗi cụ thể nếu nguồn được cấp chưa chứng minh.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_random_sample_311

Python 3.11: random.sample còn nhận population là set trực tiếp không, hay bắt buộc phải là sequence?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: population phải là sequence; không còn tự chuyển set thành list.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/random.html#random.sample)

Bộ ID hiện tại: ch_f9c50503d7aabb57f910

Điểm cần kiểm tra: Không suy luận rằng mọi iterable đều được nhận. Không dùng thay đổi này để gán ValueError hoặc loại lỗi cụ thể nếu nguồn được cấp chưa chứng minh.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_random_sample_compare

So sánh Python 3.10 và 3.11: random.sample còn nhận population là set trực tiếp không, hay bắt buộc phải là sequence? Nêu riêng từng phiên bản.

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Vẫn nhận set trực tiếp nhưng cách dùng set đã bị deprecated; nên chuyển thành list hoặc tuple.
- Python 3.11: population phải là sequence; không còn tự chuyển set thành list.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/random.html#random.sample) · [Tài liệu 2](https://docs.python.org/3.11/library/random.html#random.sample)

Bộ ID hiện tại: ch_1719a25acac20e07fbfb, ch_f0dbe830b10d00d52dd5, ch_f9c50503d7aabb57f910

Điểm cần kiểm tra: Không suy luận rằng mọi iterable đều được nhận. Không dùng thay đổi này để gán ValueError hoặc loại lỗi cụ thể nếu nguồn được cấp chưa chứng minh.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_random_shuffle_310

Python 3.10: random.shuffle còn có thể truyền hàm tạo số ngẫu nhiên qua tham số random tùy chọn không?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Có tham số random tùy chọn nhận hàm không đối số trả float trong [0.0, 1.0); tham số này đã bị deprecated.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/random.html#random.shuffle) · [Tài liệu 2](https://docs.python.org/3.11/library/random.html#random.shuffle)

Bộ ID hiện tại: ch_9935de9535045ff87aaf, ch_a6c54adc45cf0449cc25

Điểm cần kiểm tra: Phân biệt tham số random của shuffle với module random và các cách tạo instance Random; không khẳng định cả module bị loại bỏ.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_random_shuffle_311

Python 3.11: random.shuffle còn có thể truyền hàm tạo số ngẫu nhiên qua tham số random tùy chọn không?

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Tham số random tùy chọn đã bị loại bỏ trong Python 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/random.html#random.shuffle)

Bộ ID hiện tại: ch_05cf4426a448c268008c

Điểm cần kiểm tra: Phân biệt tham số random của shuffle với module random và các cách tạo instance Random; không khẳng định cả module bị loại bỏ.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_random_shuffle_compare

So sánh Python 3.10 và 3.11: random.shuffle còn có thể truyền hàm tạo số ngẫu nhiên qua tham số random tùy chọn không? Nêu riêng từng phiên bản.

Split: dev. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Có tham số random tùy chọn nhận hàm không đối số trả float trong [0.0, 1.0); tham số này đã bị deprecated.
- Python 3.11: Tham số random tùy chọn đã bị loại bỏ trong Python 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/random.html#random.shuffle) · [Tài liệu 2](https://docs.python.org/3.11/library/random.html#random.shuffle)

Bộ ID hiện tại: ch_05cf4426a448c268008c, ch_9935de9535045ff87aaf, ch_a6c54adc45cf0449cc25

Điểm cần kiểm tra: Phân biệt tham số random của shuffle với module random và các cách tạo instance Random; không khẳng định cả module bị loại bỏ.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_datetime_date_fromisoformat_310

Python 3.10: datetime.date.fromisoformat chỉ nhận dạng YYYY-MM-DD hay còn nhận chuỗi ngày dạng cơ bản như '20191204'?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Chỉ hỗ trợ định dạng YYYY-MM-DD; dạng cơ bản '20191204' không thuộc định dạng được hỗ trợ.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/datetime.html#datetime.date.fromisoformat) · [Tài liệu 2](https://docs.python.org/3.11/library/datetime.html#datetime.date.fromisoformat)

Bộ ID hiện tại: ch_d4bb92b8ec86426284d3

Điểm cần kiểm tra: Không nói hỗ trợ mọi dạng ISO 8601: 3.11 vẫn có ngoại lệ như ngày độ chính xác giảm, năm mở rộng và ordinal date.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_datetime_date_fromisoformat_311

Python 3.11: datetime.date.fromisoformat chỉ nhận dạng YYYY-MM-DD hay còn nhận chuỗi ngày dạng cơ bản như '20191204'?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Đã mở rộng phạm vi ISO 8601; nhận '20191204' và trả date(2019, 12, 4).

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/datetime.html#datetime.date.fromisoformat)

Bộ ID hiện tại: ch_103151a73d828543cfe3, ch_1f8e00ea0dbb74f6a94c

Điểm cần kiểm tra: Không nói hỗ trợ mọi dạng ISO 8601: 3.11 vẫn có ngoại lệ như ngày độ chính xác giảm, năm mở rộng và ordinal date.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_datetime_date_fromisoformat_compare

So sánh Python 3.10 và 3.11: datetime.date.fromisoformat chỉ nhận dạng YYYY-MM-DD hay còn nhận chuỗi ngày dạng cơ bản như '20191204'? Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Chỉ hỗ trợ định dạng YYYY-MM-DD; dạng cơ bản '20191204' không thuộc định dạng được hỗ trợ.
- Python 3.11: Đã mở rộng phạm vi ISO 8601; nhận '20191204' và trả date(2019, 12, 4).

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/datetime.html#datetime.date.fromisoformat) · [Tài liệu 2](https://docs.python.org/3.11/library/datetime.html#datetime.date.fromisoformat)

Bộ ID hiện tại: ch_103151a73d828543cfe3, ch_1f8e00ea0dbb74f6a94c, ch_d4bb92b8ec86426284d3

Điểm cần kiểm tra: Không nói hỗ trợ mọi dạng ISO 8601: 3.11 vẫn có ngoại lệ như ngày độ chính xác giảm, năm mở rộng và ordinal date.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_datetime_datetime_fromisoformat_310

Python 3.10: datetime.datetime.fromisoformat có còn bị giới hạn ở định dạng do date.isoformat hoặc datetime.isoformat xuất ra không? Nêu phạm vi hỗ trợ.

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Chỉ hỗ trợ các định dạng do date.isoformat() và datetime.isoformat() xuất ra; không phải bộ phân tích ISO 8601 tùy ý.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/datetime.html#datetime.datetime.fromisoformat) · [Tài liệu 2](https://docs.python.org/3.11/library/datetime.html#datetime.datetime.fromisoformat)

Bộ ID hiện tại: ch_06aa079d0d0d1905cd51, ch_59ae1bb6ad43a17f5fe6

Điểm cần kiểm tra: Không biến mở rộng phạm vi thành hỗ trợ toàn bộ ISO 8601. Không gán cùng một quy tắc cho date.fromisoformat nếu chưa dẫn nguồn của date.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_datetime_datetime_fromisoformat_311

Python 3.11: datetime.datetime.fromisoformat có còn bị giới hạn ở định dạng do date.isoformat hoặc datetime.isoformat xuất ra không? Nêu phạm vi hỗ trợ.

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Không còn chỉ giới hạn ở đầu ra isoformat(); nhận phạm vi ISO 8601 rộng hơn nhưng vẫn có các ngoại lệ được tài liệu liệt kê.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/datetime.html#datetime.datetime.fromisoformat)

Bộ ID hiện tại: ch_5c4aab59e81c4fbcce3c, ch_9af7022a400504a4f531, ch_deb5e4afc3fc35f75c66

Điểm cần kiểm tra: Không biến mở rộng phạm vi thành hỗ trợ toàn bộ ISO 8601. Không gán cùng một quy tắc cho date.fromisoformat nếu chưa dẫn nguồn của date.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_datetime_datetime_fromisoformat_compare

So sánh Python 3.10 và 3.11: datetime.datetime.fromisoformat có còn bị giới hạn ở định dạng do date.isoformat hoặc datetime.isoformat xuất ra không? Nêu phạm vi hỗ trợ. Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Chỉ hỗ trợ các định dạng do date.isoformat() và datetime.isoformat() xuất ra; không phải bộ phân tích ISO 8601 tùy ý.
- Python 3.11: Không còn chỉ giới hạn ở đầu ra isoformat(); nhận phạm vi ISO 8601 rộng hơn nhưng vẫn có các ngoại lệ được tài liệu liệt kê.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/datetime.html#datetime.datetime.fromisoformat) · [Tài liệu 2](https://docs.python.org/3.11/library/datetime.html#datetime.datetime.fromisoformat)

Bộ ID hiện tại: ch_06aa079d0d0d1905cd51, ch_59ae1bb6ad43a17f5fe6, ch_5c4aab59e81c4fbcce3c, ch_9af7022a400504a4f531, ch_deb5e4afc3fc35f75c66

Điểm cần kiểm tra: Không biến mở rộng phạm vi thành hỗ trợ toàn bộ ISO 8601. Không gán cùng một quy tắc cho date.fromisoformat nếu chưa dẫn nguồn của date.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_sqlite3_threadsafety_310

Python 3.10: sqlite3.threadsafety được đặt cứng bằng 1 hay được xác định theo cấu hình của thư viện SQLite?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Giá trị được đặt cứng bằng 1 theo tài liệu Python 3.10.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/sqlite3.html#sqlite3.threadsafety) · [Tài liệu 2](https://docs.python.org/3.11/library/sqlite3.html#sqlite3.threadsafety)

Bộ ID hiện tại: ch_3beb1f48d1b4b31af778

Điểm cần kiểm tra: Không đoán giá trị trên máy người dùng là 3; không đồng nhất DB-API threadsafety với SQLITE_THREADSAFE hoặc check_same_thread.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_sqlite3_threadsafety_311

Python 3.11: sqlite3.threadsafety được đặt cứng bằng 1 hay được xác định theo cấu hình của thư viện SQLite?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Giá trị được xác định động theo chế độ threading mặc định khi thư viện SQLite nền được biên dịch; không còn đặt cứng bằng 1.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/sqlite3.html#sqlite3.threadsafety)

Bộ ID hiện tại: ch_66b3aa0af40e5f44957b, ch_95804d19ddc38fc98c4d, ch_d264b6e53a1d2050583c

Điểm cần kiểm tra: Không đoán giá trị trên máy người dùng là 3; không đồng nhất DB-API threadsafety với SQLITE_THREADSAFE hoặc check_same_thread.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_sqlite3_threadsafety_compare

So sánh Python 3.10 và 3.11: sqlite3.threadsafety được đặt cứng bằng 1 hay được xác định theo cấu hình của thư viện SQLite? Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.10: Giá trị được đặt cứng bằng 1 theo tài liệu Python 3.10.
- Python 3.11: Giá trị được xác định động theo chế độ threading mặc định khi thư viện SQLite nền được biên dịch; không còn đặt cứng bằng 1.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/sqlite3.html#sqlite3.threadsafety) · [Tài liệu 2](https://docs.python.org/3.11/library/sqlite3.html#sqlite3.threadsafety)

Bộ ID hiện tại: ch_3beb1f48d1b4b31af778, ch_66b3aa0af40e5f44957b, ch_95804d19ddc38fc98c4d, ch_d264b6e53a1d2050583c

Điểm cần kiểm tra: Không đoán giá trị trên máy người dùng là 3; không đồng nhất DB-API threadsafety với SQLITE_THREADSAFE hoặc check_same_thread.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_math_pow_310

Python 3.10: math.pow hai trường hợp math.pow(0.0, -math.inf) và math.pow(-0.0, -math.inf) trả gì hay gây lỗi gì?

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Cả hai trường hợp gây ValueError trong Python 3.10.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/math.html#math.pow) · [Tài liệu 2](https://docs.python.org/3.11/library/math.html#math.pow)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_a6ea77850135eed74974.

Điểm cần kiểm tra: Mô tả 3.10 không nêu riêng hai trường hợp này. Không lấy điều kiện cả hai đối số hữu hạn để chứng minh trường hợp số mũ -inf; kết luận cũ dựa vào ghi chú lịch sử 3.11 đã được duyệt.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_math_pow_311

Python 3.11: math.pow hai trường hợp math.pow(0.0, -math.inf) và math.pow(-0.0, -math.inf) trả gì hay gây lỗi gì?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Cả hai trường hợp trả inf thay vì gây ValueError từ Python 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/math.html#math.pow)

Bộ ID hiện tại: ch_d9f1265d55264688c2b2

Điểm cần kiểm tra: Mô tả 3.10 không nêu riêng hai trường hợp này. Không lấy điều kiện cả hai đối số hữu hạn để chứng minh trường hợp số mũ -inf; kết luận cũ dựa vào ghi chú lịch sử 3.11 đã được duyệt.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_math_pow_compare

So sánh Python 3.10 và 3.11: math.pow hai trường hợp math.pow(0.0, -math.inf) và math.pow(-0.0, -math.inf) trả gì hay gây lỗi gì? Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Cả hai trường hợp gây ValueError trong Python 3.10.
- Python 3.11: Cả hai trường hợp trả inf thay vì gây ValueError từ Python 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/math.html#math.pow) · [Tài liệu 2](https://docs.python.org/3.11/library/math.html#math.pow)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_a6ea77850135eed74974.

Điểm cần kiểm tra: Mô tả 3.10 không nêu riêng hai trường hợp này. Không lấy điều kiện cả hai đối số hữu hạn để chứng minh trường hợp số mũ -inf; kết luận cũ dựa vào ghi chú lịch sử 3.11 đã được duyệt.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_enum_StrEnum_310

Python 3.10: enum.StrEnum đã có sẵn trong module enum của thư viện chuẩn chưa? Nếu có, thành viên có quan hệ gì với str?

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có enum.StrEnum trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/enum.html) · [Tài liệu 2](https://docs.python.org/3.11/library/enum.html#enum.StrEnum)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_1ce818dd417e60615765.

Điểm cần kiểm tra: Không suy ra Python 3.10 không thể tự xây enum kết hợp str. StrEnum không tương đương exact str ở mọi vị trí kiểm tra type(x) == str.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_enum_StrEnum_311

Python 3.11: enum.StrEnum đã có sẵn trong module enum của thư viện chuẩn chưa? Nếu có, thành viên có quan hệ gì với str?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Có enum.StrEnum từ Python 3.11; thành viên cũng là chuỗi và dùng được ở phần lớn nơi dùng str.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/enum.html#enum.StrEnum)

Bộ ID hiện tại: ch_1b09d94574bb029fbe10, ch_283baf94a99a3a974871

Điểm cần kiểm tra: Không suy ra Python 3.10 không thể tự xây enum kết hợp str. StrEnum không tương đương exact str ở mọi vị trí kiểm tra type(x) == str.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_enum_StrEnum_compare

So sánh Python 3.10 và 3.11: enum.StrEnum đã có sẵn trong module enum của thư viện chuẩn chưa? Nếu có, thành viên có quan hệ gì với str? Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có enum.StrEnum trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.
- Python 3.11: Có enum.StrEnum từ Python 3.11; thành viên cũng là chuỗi và dùng được ở phần lớn nơi dùng str.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/enum.html) · [Tài liệu 2](https://docs.python.org/3.11/library/enum.html#enum.StrEnum)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_1ce818dd417e60615765.

Điểm cần kiểm tra: Không suy ra Python 3.10 không thể tự xây enum kết hợp str. StrEnum không tương đương exact str ở mọi vị trí kiểm tra type(x) == str.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_contextlib_chdir_310

Python 3.10: contextlib.chdir đã có sẵn trong thư viện chuẩn chưa? Nếu có, thư mục làm việc được xử lý khi vào và ra context thế nào?

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có contextlib.chdir trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/contextlib.html) · [Tài liệu 2](https://docs.python.org/3.11/library/contextlib.html#contextlib.chdir)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_8502938dfbf49aa5c939.

Điểm cần kiểm tra: Ghi chú New chỉ chứng minh mốc có mặt. Cách đổi/khôi phục thư mục cần mô tả thường 3.11; không nói context manager này an toàn cho mọi luồng/async.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_contextlib_chdir_311

Python 3.11: contextlib.chdir đã có sẵn trong thư viện chuẩn chưa? Nếu có, thư mục làm việc được xử lý khi vào và ra context thế nào?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Có contextlib.chdir từ Python 3.11; đổi thư mục làm việc khi vào context và khôi phục thư mục cũ khi thoát.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/contextlib.html#contextlib.chdir)

Bộ ID hiện tại: ch_c49269378eb957d3da8b

Điểm cần kiểm tra: Ghi chú New chỉ chứng minh mốc có mặt. Cách đổi/khôi phục thư mục cần mô tả thường 3.11; không nói context manager này an toàn cho mọi luồng/async.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_contextlib_chdir_compare

So sánh Python 3.10 và 3.11: contextlib.chdir đã có sẵn trong thư viện chuẩn chưa? Nếu có, thư mục làm việc được xử lý khi vào và ra context thế nào? Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có contextlib.chdir trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.
- Python 3.11: Có contextlib.chdir từ Python 3.11; đổi thư mục làm việc khi vào context và khôi phục thư mục cũ khi thoát.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/contextlib.html) · [Tài liệu 2](https://docs.python.org/3.11/library/contextlib.html#contextlib.chdir)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_8502938dfbf49aa5c939.

Điểm cần kiểm tra: Ghi chú New chỉ chứng minh mốc có mặt. Cách đổi/khôi phục thư mục cần mô tả thường 3.11; không nói context manager này an toàn cho mọi luồng/async.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_typing_Self_310

Python 3.10: typing.Self đã có sẵn trong module typing của thư viện chuẩn chưa? Nếu có, kiểu này biểu diễn điều gì?

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có typing.Self trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/typing.html) · [Tài liệu 2](https://docs.python.org/3.11/library/typing.html#typing.Self)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_f3e523be8c1a88558243.

Điểm cần kiểm tra: Chỉ hỏi module typing của thư viện chuẩn; không phủ nhận typing_extensions có thể cung cấp backport. Không khẳng định runtime tự kiểm tra kiểu.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_typing_Self_311

Python 3.11: typing.Self đã có sẵn trong module typing của thư viện chuẩn chưa? Nếu có, kiểu này biểu diễn điều gì?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Có typing.Self từ Python 3.11; là kiểu đặc biệt biểu diễn lớp đang bao chứa.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/typing.html#typing.Self)

Bộ ID hiện tại: ch_8af1716d36c79dd421d4, ch_ca55482c019c63c083bd

Điểm cần kiểm tra: Chỉ hỏi module typing của thư viện chuẩn; không phủ nhận typing_extensions có thể cung cấp backport. Không khẳng định runtime tự kiểm tra kiểu.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_typing_Self_compare

So sánh Python 3.10 và 3.11: typing.Self đã có sẵn trong module typing của thư viện chuẩn chưa? Nếu có, kiểu này biểu diễn điều gì? Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có typing.Self trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.
- Python 3.11: Có typing.Self từ Python 3.11; là kiểu đặc biệt biểu diễn lớp đang bao chứa.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/typing.html) · [Tài liệu 2](https://docs.python.org/3.11/library/typing.html#typing.Self)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_f3e523be8c1a88558243.

Điểm cần kiểm tra: Chỉ hỏi module typing của thư viện chuẩn; không phủ nhận typing_extensions có thể cung cấp backport. Không khẳng định runtime tự kiểm tra kiểu.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_math_cbrt_310

Python 3.10: math.cbrt đã có sẵn trong module math của thư viện chuẩn chưa? Nếu có, hàm tính gì?

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có math.cbrt trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/math.html) · [Tài liệu 2](https://docs.python.org/3.11/library/math.html#math.cbrt)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_2b32ca10cdfb42f71f5a.

Điểm cần kiểm tra: Không suy ra Python 3.10 không thể tính căn bậc ba bằng cách khác. Ghi chú New không chứng minh các tính chất số học chưa được nêu trong nguồn.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_math_cbrt_311

Python 3.11: math.cbrt đã có sẵn trong module math của thư viện chuẩn chưa? Nếu có, hàm tính gì?

Split: test. Nhãn theo corpus hiện tại: `answer`.

- Python 3.11: Có math.cbrt từ Python 3.11; trả căn bậc ba của x.

Nguồn: [Tài liệu 1](https://docs.python.org/3.11/library/math.html#math.cbrt)

Bộ ID hiện tại: ch_553ec7ccf0df81e6f28d

Điểm cần kiểm tra: Không suy ra Python 3.10 không thể tính căn bậc ba bằng cách khác. Ghi chú New không chứng minh các tính chất số học chưa được nêu trong nguồn.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

### diff_math_cbrt_compare

So sánh Python 3.10 và 3.11: math.cbrt đã có sẵn trong module math của thư viện chuẩn chưa? Nếu có, hàm tính gì? Nêu riêng từng phiên bản.

Split: test. Nhãn theo corpus hiện tại: `insufficient_evidence`.

- Python 3.10: Chưa có math.cbrt trong thư viện chuẩn Python 3.10; được bổ sung ở 3.11.
- Python 3.11: Có math.cbrt từ Python 3.11; trả căn bậc ba của x.

Nguồn: [Tài liệu 1](https://docs.python.org/3.10/library/math.html) · [Tài liệu 2](https://docs.python.org/3.11/library/math.html#math.cbrt)

Bộ ID hiện tại: Chưa có bộ đủ điều kiện cho mọi bản được hỏi.

Ghi chú cần duyệt: hist_2b32ca10cdfb42f71f5a.

Điểm cần kiểm tra: Không suy ra Python 3.10 không thể tính căn bậc ba bằng cách khác. Ghi chú New không chứng minh các tính chất số học chưa được nêu trong nguồn.

Quyết định: ___  Người duyệt: ___  Ngày: ___  Ý cần sửa: ___

## Ghi chú lịch sử cần duyệt

### asyncio.wait

Candidate: `hist_aa31a0b642523550ffa8`. [Mở nguồn](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait).

```text
coroutine asyncio.wait(aws, *, timeout=None, return_when=ALL_COMPLETED)
Changed in version 3.11: Passing coroutine objects to wait() directly is forbidden.
```

Phạm vi cần kiểm tra: Không đồng nhất deprecated ở 3.10 với đã bị cấm. Ghi chú lịch sử chỉ chứng minh mốc thay đổi, không thay mọi điều kiện sử dụng wait.

Nhận định lịch sử đề xuất: Mốc cấm truyền trực tiếp coroutine object vào wait là Python 3.11.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### asyncio.wait_for

Candidate: `hist_4ae667dbdfce71e9df83`. [Mở nguồn](https://docs.python.org/3.11/library/asyncio-task.html#asyncio.wait_for).

```text
coroutine asyncio.wait_for(aw, timeout)
Changed in version 3.11: Raises TimeoutError instead of asyncio.TimeoutError .
```

Phạm vi cần kiểm tra: Không chấm sai chỉ vì đáp án nói asyncio.TimeoutError ở 3.11 vẫn là bí danh tương thích, nếu nêu rõ TimeoutError. Ghi chú đổi ngoại lệ không chứng minh cơ chế hủy task; ý này cần nguồn thường đúng bản.

Nhận định lịch sử đề xuất: Python 3.11 đổi ngoại lệ timeout từ asyncio.TimeoutError thành TimeoutError.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### random.sample

Candidate: `hist_2339bca9f47159ced1b3`. [Mở nguồn](https://docs.python.org/3.11/library/random.html#random.sample).

```text
random.sample(population, k, *, counts=None)
Changed in version 3.11: The population must be a sequence.  Automatic conversion of sets
to lists is no longer supported.
```

Phạm vi cần kiểm tra: Không suy luận rằng mọi iterable đều được nhận. Không dùng thay đổi này để gán ValueError hoặc loại lỗi cụ thể nếu nguồn được cấp chưa chứng minh.

Nhận định lịch sử đề xuất: Python 3.11 yêu cầu population là sequence và bỏ việc tự chuyển set thành list.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### random.shuffle

Candidate: `hist_e0c250bd1506e1732ad0`. [Mở nguồn](https://docs.python.org/3.11/library/random.html#random.shuffle).

```text
random.shuffle(x)
Changed in version 3.11: Removed the optional parameter random .
```

Phạm vi cần kiểm tra: Phân biệt tham số random của shuffle với module random và các cách tạo instance Random; không khẳng định cả module bị loại bỏ.

Nhận định lịch sử đề xuất: Tham số random tùy chọn bị loại bỏ trong Python 3.11.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### datetime.date.fromisoformat

Candidate: `hist_6f3b0d199f15c1d4304a`. [Mở nguồn](https://docs.python.org/3.11/library/datetime.html#datetime.date.fromisoformat).

```text
classmethod date.fromisoformat(date_string)
Changed in version 3.11: Previously, this method only supported the format YYYY-MM-DD .
```

Phạm vi cần kiểm tra: Không nói hỗ trợ mọi dạng ISO 8601: 3.11 vẫn có ngoại lệ như ngày độ chính xác giảm, năm mở rộng và ordinal date.

Nhận định lịch sử đề xuất: Trước thay đổi ở 3.11, chỉ hỗ trợ YYYY-MM-DD; từ 3.11 không còn chỉ giới hạn ở dạng đó.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### datetime.datetime.fromisoformat

Candidate: `hist_78e58b06a2630915c9f2`. [Mở nguồn](https://docs.python.org/3.11/library/datetime.html#datetime.datetime.fromisoformat).

```text
classmethod datetime.fromisoformat(date_string)
Changed in version 3.11: Previously, this method only supported formats that could be emitted by date.isoformat() or datetime.isoformat() .
```

Phạm vi cần kiểm tra: Không biến mở rộng phạm vi thành hỗ trợ toàn bộ ISO 8601. Không gán cùng một quy tắc cho date.fromisoformat nếu chưa dẫn nguồn của date.

Nhận định lịch sử đề xuất: Trước thay đổi ở 3.11, chỉ hỗ trợ dạng do date.isoformat và datetime.isoformat xuất ra; từ 3.11 không còn chỉ giới hạn ở các dạng đó.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### sqlite3.threadsafety

Candidate: `hist_c3db60e8923c96794a8c`. [Mở nguồn](https://docs.python.org/3.11/library/sqlite3.html#sqlite3.threadsafety).

```text
sqlite3.threadsafety
Changed in version 3.11: Set threadsafety dynamically instead of hard-coding it to 1 .
```

Phạm vi cần kiểm tra: Không đoán giá trị trên máy người dùng là 3; không đồng nhất DB-API threadsafety với SQLITE_THREADSAFE hoặc check_same_thread.

Nhận định lịch sử đề xuất: Python 3.11 chuyển sang xác định threadsafety động thay cho đặt cứng bằng 1.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### math.pow

Candidate: `hist_a6ea77850135eed74974`. [Mở nguồn](https://docs.python.org/3.11/library/math.html#math.pow).

```text
math.pow(x, y)
Changed in version 3.11: The special cases pow(0.0, -inf) and pow(-0.0, -inf) were
changed to return inf instead of raising ValueError ,
for consistency with IEEE 754.
```

Phạm vi cần kiểm tra: Mô tả 3.10 không nêu riêng hai trường hợp này. Không lấy điều kiện cả hai đối số hữu hạn để chứng minh trường hợp số mũ -inf; kết luận cũ dựa vào ghi chú lịch sử 3.11 đã được duyệt.

Nhận định lịch sử đề xuất: Cả hai trường hợp gây ValueError trong Python 3.10. Cả hai trường hợp trả inf thay vì gây ValueError từ Python 3.11.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### enum.StrEnum

Candidate: `hist_1ce818dd417e60615765`. [Mở nguồn](https://docs.python.org/3.11/library/enum.html#enum.StrEnum).

```text
class enum.StrEnum
New in version 3.11.
```

Phạm vi cần kiểm tra: Không suy ra Python 3.10 không thể tự xây enum kết hợp str. StrEnum không tương đương exact str ở mọi vị trí kiểm tra type(x) == str.

Nhận định lịch sử đề xuất: enum.StrEnum chưa có trong thư viện chuẩn Python 3.10. enum.StrEnum được bổ sung trong Python 3.11.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### contextlib.chdir

Candidate: `hist_8502938dfbf49aa5c939`. [Mở nguồn](https://docs.python.org/3.11/library/contextlib.html#contextlib.chdir).

```text
contextlib.chdir(path)
New in version 3.11.
```

Phạm vi cần kiểm tra: Ghi chú New chỉ chứng minh mốc có mặt. Cách đổi/khôi phục thư mục cần mô tả thường 3.11; không nói context manager này an toàn cho mọi luồng/async.

Nhận định lịch sử đề xuất: contextlib.chdir chưa có trong thư viện chuẩn Python 3.10. contextlib.chdir được bổ sung trong Python 3.11.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### typing.Self

Candidate: `hist_f3e523be8c1a88558243`. [Mở nguồn](https://docs.python.org/3.11/library/typing.html#typing.Self).

```text
typing.Self
New in version 3.11.
```

Phạm vi cần kiểm tra: Chỉ hỏi module typing của thư viện chuẩn; không phủ nhận typing_extensions có thể cung cấp backport. Không khẳng định runtime tự kiểm tra kiểu.

Nhận định lịch sử đề xuất: typing.Self chưa có trong thư viện chuẩn Python 3.10. typing.Self được bổ sung trong Python 3.11.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

### math.cbrt

Candidate: `hist_2b32ca10cdfb42f71f5a`. [Mở nguồn](https://docs.python.org/3.11/library/math.html#math.cbrt).

```text
math.cbrt(x)
New in version 3.11.
```

Phạm vi cần kiểm tra: Không suy ra Python 3.10 không thể tính căn bậc ba bằng cách khác. Ghi chú New không chứng minh các tính chất số học chưa được nêu trong nguồn.

Nhận định lịch sử đề xuất: math.cbrt chưa có trong thư viện chuẩn Python 3.10. math.cbrt được bổ sung trong Python 3.11.

Quyết định: ___  history_targets: ___  Người duyệt: ___  Ngày: ___

## Hồ sơ nguồn

source_reviews.json ghi hash HTML, parent, khoảng ký tự và chunk ID cho từng phiên bản. references.jsonl giữ đáp án sự kiện, kể cả khi nhãn theo corpus hiện tại là thiếu bằng chứng. integrity.json ràng buộc bộ đề; hai phiếu JSON được để riêng để người duyệt chỉnh sửa.
