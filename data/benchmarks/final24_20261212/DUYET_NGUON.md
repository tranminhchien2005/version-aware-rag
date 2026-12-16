# Phiếu duyệt 24 câu P0 trước khi chạy Gemini

**Cần bạn duyệt câu hỏi, ý trả lời và nguồn.** Mỗi mục có đường dẫn tài liệu và trích đoạn từ đúng kho của bản P0. Khi đọc xong, bạn có thể nhắn “Tôi đã đối chiếu và duyệt 01–24” hoặc nêu số câu cần sửa. Có thể duyệt theo từng nhóm. Chưa có câu nào được tự động xác nhận.

Câu 01–06 dùng 3.10, câu 07–12 dùng 3.11, câu 13–20 đối chiếu hai bản, câu 21–24 kiểm tra cách xử lý yêu cầu. Với câu hỏi về chữ ký, nhiều đoạn cùng có chữ ký đầy đủ. Phiếu này chỉ hiện các đoạn đại diện. [Bộ ID chấp nhận](questions.jsonl) lưu các phương án tương đương.

Mã kiểm tra câu và nguồn `2b4dc2648bd53ed22673e72286888d3c9a61f8adb0dc13403aa8e0b2ef4e6a03`.

## I. Python 3.10

### 01 · linecache.getline

Python 3.10, nếu linecache.getline không đọc được dòng yêu cầu thì hàm trả gì? Khi tìm thấy dòng, ký tự xuống dòng cuối có được giữ lại không?

- Khi gặp lỗi, hàm trả chuỗi rỗng thay vì ném ngoại lệ.
- Dòng tìm thấy bao gồm ký tự xuống dòng ở cuối.

[Python 3.10](https://docs.python.org/3.10/library/linecache.html#linecache.getline) · `ch_8995f6c7ea45c1038b2d`

> `linecache.getline(filename, lineno, module_globals=None) Get line lineno from file named filename . This function will never raise an exception — it will return '' on errors (the terminating newline character will be included for lines that are found).`

### 02 · difflib.get_close_matches

Mình cần gợi ý từ gần giống trong một danh sách. Python 3.10 có hàm nào trong difflib cho việc này? Mặc định lấy tối đa bao nhiêu kết quả và xếp theo thứ tự nào?

- difflib.get_close_matches mặc định trả tối đa 3 kết quả.
- Kết quả có độ tương đồng cao nhất đứng trước.

Có thể dùng cả hai đoạn dưới đây hoặc chỉ dùng đoạn `ch_caa1c0b8a9919fd31b09`. Đoạn này nêu `n=3`, giới hạn tối đa `n` kết quả và thứ tự tương đồng giảm dần.

[Python 3.10](https://docs.python.org/3.10/library/difflib.html#difflib.get_close_matches) · `ch_4457d85f11f9a1741d7d`

> `difflib.get_close_matches(word, possibilities, n=3, cutoff=0.6) sequences against which to match word (typically a list of strings). Optional argument n (default 3 ) is the maximum number of close matches to return; n must be greater than 0 .`

[Python 3.10](https://docs.python.org/3.10/library/difflib.html#difflib.get_close_matches) · `ch_caa1c0b8a9919fd31b09`

> `difflib.get_close_matches(word, possibilities, n=3, cutoff=0.6) Optional argument cutoff (default 0.6 ) is a float in the range [0, 1]. Possibilities that don’t score at least that similar to word are ignored. The best (no more than n ) matches among the possibilities are returned in a list, sorted by similarity score, most similar first.`

### 03 · filecmp.cmp

Trong Python 3.10, khi để mặc định filecmp.cmp, hai tệp trùng loại, kích thước và thời điểm sửa đổi thì có thể được coi là bằng nhau chỉ dựa vào những thông tin đó không?

- Có. Mặc định shallow=True và hai chữ ký os.stat gồm loại tệp, kích thước và thời điểm sửa đổi giống nhau thì hai tệp được coi là bằng nhau.

[Python 3.10](https://docs.python.org/3.10/library/filecmp.html#filecmp.cmp) · `ch_0c88d7c31ee20ceb6e6e`

> `filecmp.cmp(f1, f2, shallow=True) Compare the files named f1 and f2 , returning True if they seem equal, False otherwise. If shallow is true and the os.stat() signatures (file type, size, and`

[Python 3.10](https://docs.python.org/3.10/library/filecmp.html#filecmp.cmp) · `ch_f45c17a476d0e624595a`

> `filecmp.cmp(f1, f2, shallow=True) modification time) of both files are identical, the files are taken to be equal. Otherwise, the files are treated as different if their sizes or contents differ. Note that no external programs are called from this function, giving it portability and efficiency.`

### 04 · tarfile.is_tarfile

Trong Python 3.10, mình đã mở một tệp và muốn biết thư viện tarfile có đọc được nó như một kho tar không. Dùng hàm nào? Có truyền trực tiếp đối tượng tệp được không?

- tarfile.is_tarfile trả True khi đó là kho tar mà module đọc được.
- Có thể truyền đối tượng tệp hoặc đối tượng giống tệp.

[Python 3.10](https://docs.python.org/3.10/library/tarfile.html#tarfile.is_tarfile) · `ch_cc3dea1cadc716d4d282`

> `tarfile.is_tarfile(name) Changed in version 3.9: Support for file and file-like objects. tarfile.is_tarfile(name) Return True if name is a tar archive file, that the tarfile module can read. name may be a str , file, or file-like object. Changed in version 3.9: Support for file and file-like objects.`

### 05 · textwrap.shorten

Ở Python 3.10, textwrap.shorten xử lý khoảng trắng trước khi kiểm tra độ rộng ra sao? Nếu văn bản vẫn quá dài thì hàm bỏ phần nào?

- Các khoảng trắng được thu gọn thành dấu cách đơn trước khi xét độ rộng.
- Hàm bỏ đủ số từ ở cuối để phần còn lại cùng placeholder vừa giới hạn.

[Python 3.10](https://docs.python.org/3.10/library/textwrap.html#textwrap.shorten) · `ch_02c17c8458dfed4e1e62`

> `textwrap.shorten(text, width, *, fix_sentence_endings=False, break_long_words=True, break_on_hyphens=True, placeholder=' [...]') First the whitespace in text is collapsed (all whitespace is replaced by single spaces). If the result fits in the width , it is returned.`

[Python 3.10](https://docs.python.org/3.10/library/textwrap.html#textwrap.shorten) · `ch_0c1e7d5d62532b15a1ab`

> `textwrap.shorten(text, width, *, fix_sentence_endings=False, break_long_words=True, break_on_hyphens=True, placeholder=' [...]') Otherwise, enough words are dropped from the end so that the remaining words plus the placeholder fit within width :`

### 06 · queue.Queue.get_nowait

Trong Python 3.10, queue.Queue.get_nowait() tương đương cách gọi get nào và sẽ làm gì nếu hàng đợi đang rỗng?

- get_nowait() tương đương get(False), tức get(block=False).
- Nếu không có phần tử sẵn, thao tác không chờ và ném ngoại lệ Empty.

[Python 3.10](https://docs.python.org/3.10/library/queue.html#queue.Queue.get_nowait) · `ch_3b9ccfb7d566cea49bde`

> `Queue.get_nowait() Equivalent to get(False) .`

[Python 3.10](https://docs.python.org/3.10/library/queue.html#queue.Queue.get) · `ch_d6b66a0b9e1a9b49a765`

> `Queue.get(block=True, timeout=None) raises the Empty exception if no item was available within that time. Otherwise ( block is false), return an item if one is immediately available, else raise the Empty exception ( timeout is ignored in that case).`

## II. Python 3.11

### 07 · fileinput.filename

Trong Python 3.11, sau khi gọi fileinput.input() và khi phiên đọc vẫn đang mở, fileinput.filename() trả về gì trước khi đọc dòng đầu tiên? Khi đang đọc một tệp, hàm trả về gì?

- Trước dòng đầu tiên, hàm trả None.
- Trong khi đọc, hàm trả tên tệp hiện tại.

[Python 3.11](https://docs.python.org/3.11/library/fileinput.html#fileinput.filename) · `ch_cd2487905bcd7a73d28f`

> `fileinput.filename() Return the name of the file currently being read. Before the first line has been read, returns None .`

### 08 · struct.calcsize

Mình có chuỗi định dạng dùng để đóng gói dữ liệu nhị phân. Trong module struct của Python 3.11, hàm nào cho biết kết quả đóng gói sẽ chiếm bao nhiêu byte?

- struct.calcsize(format) cho biết kích thước của cấu trúc, cũng là số byte mà pack tạo theo định dạng đó.

[Python 3.11](https://docs.python.org/3.11/library/struct.html#struct.calcsize) · `ch_d740db4f0eb7d3f3c830`

> `struct.calcsize(format) Return the size of the struct (and hence of the bytes object produced by pack(format, ...) ) corresponding to the format string format .`

### 09 · unicodedata.name

Python 3.11, khi ký tự chưa có tên Unicode, unicodedata.name xử lý thế nào nếu có truyền default và nếu bỏ qua đối số đó?

- Nếu có default thì trả về giá trị đó.
- Nếu không truyền default thì ném ValueError.

[Python 3.11](https://docs.python.org/3.11/library/unicodedata.html#unicodedata.name) · `ch_fb44b69329e536b56ba8`

> `unicodedata.name(chr[, default]) Returns the name assigned to the character chr as a string. If no name is defined, default is returned, or, if not given, ValueError is raised.`

### 10 · calendar.isleap

Với Python 3.11, mình muốn dùng thư viện lịch chuẩn để kiểm tra một năm có nhuận hay không. Dùng hàm nào và kết quả của năm thường là gì?

- calendar.isleap(year) dùng để kiểm tra năm nhuận và trả False đối với năm thường.

[Python 3.11](https://docs.python.org/3.11/library/calendar.html#calendar.isleap) · `ch_de2bf9a530107c6956ca`

> `calendar.isleap(year) Returns True if year is a leap year, otherwise False .`

### 11 · html.escape

Trong Python 3.11, khi gọi html.escape với thiết lập mặc định, ngoài ba ký tự &, < và > thì cả nháy đơn lẫn nháy kép có được chuyển đổi không? Tham số nào điều khiển việc đó?

- Có. Cả nháy đơn và nháy kép đều được chuyển đổi vì tham số quote mặc định là True.

[Python 3.11](https://docs.python.org/3.11/library/html.html#html.escape) · `ch_9b21baad939b1a09b49a`

> `html.escape(s, quote=True) New in version 3.2. html.escape(s, quote=True) Convert the characters & , < and > in string s to HTML-safe sequences. Use this if you need to display text that might contain such characters in HTML. If the optional flag quote is true, the characters`

[Python 3.11](https://docs.python.org/3.11/library/html.html#html.escape) · `ch_8a91a097bcb0ab84cf13`

> `html.escape(s, quote=True) New in version 3.2. ( " ) and ( ' ) are also translated; this helps for inclusion in an HTML attribute value delimited by quotes, as in <a href="..."> . New in version 3.2.`

### 12 · string.capwords

Khi dùng string.capwords trong Python 3.11 mà bỏ qua sep, nhiều khoảng trắng liên tiếp giữa các từ và khoảng trắng ở hai đầu chuỗi sẽ ra sao?

- Các khoảng trắng liên tiếp giữa các từ được gộp thành một dấu cách.
- Khoảng trắng ở đầu và cuối chuỗi bị loại bỏ.

[Python 3.11](https://docs.python.org/3.11/library/string.html#string.capwords) · `ch_ac9ef014b17077632f1f`

> `string.capwords(s, sep=None) Split the argument into words using str.split() , capitalize each word using str.capitalize() , and join the capitalized words using str.join() . If the optional second argument sep is absent or None , runs of whitespace characters are replaced by a single space`

[Python 3.11](https://docs.python.org/3.11/library/string.html#string.capwords) · `ch_3e1e2b6267e6257eda6e`

> `string.capwords(s, sep=None) and leading and trailing whitespace are removed, otherwise sep is used to split and join the words.`

## III. Thay đổi giữa hai phiên bản

### 13 · zlib.compress

Đối chiếu chữ ký zlib.compress trong Python 3.10 và 3.11. Phiên bản nào có tham số wbits và nếu có thì giá trị mặc định là gì?

- 3.10 không có wbits trong chữ ký.
- 3.11 có wbits với mặc định MAX_WBITS.

[Python 3.10](https://docs.python.org/3.10/library/zlib.html#zlib.compress) · `ch_6b5639c81f7b0cf77678`

> `zlib.compress(data, /, level=- 1)`

[Python 3.11](https://docs.python.org/3.11/library/zlib.html#zlib.compress) · `ch_c53350a6716394d45225`

> `zlib.compress(data, /, level=-1, wbits=MAX_WBITS)`

### 14 · inspect.stack

Khi gọi inspect.stack(), tài liệu Python 3.10 và 3.11 mô tả kiểu của các phần tử trong danh sách trả về khác nhau thế nào?

- 3.10 mô tả các phần tử là named tuple FrameInfo.
- 3.11 mô tả các phần tử là đối tượng FrameInfo.

[Python 3.10](https://docs.python.org/3.10/library/inspect.html#inspect.stack) · `ch_0c5f34c17b87c88d9e60`

> `inspect.stack(context=1) Changed in version 3.5: A list of named tuples FrameInfo(frame, filename, lineno, function, code_context, index) is returned. inspect.stack(context=1) Return a list of frame records for the caller’s stack. The first entry in the returned list represents the caller; the last entry represents the outermost call on the stack.`

[Python 3.11](https://docs.python.org/3.11/library/inspect.html#inspect.stack) · `ch_64931a607a6f9c0a9eb4`

> `inspect.stack(context=1) Return a list of FrameInfo objects for the caller’s stack. The first entry in the returned list represents the caller; the last entry represents the outermost call on the stack.`

### 15 · decimal.localcontext

So sánh Python 3.10 với 3.11. Theo chữ ký decimal.localcontext, ngoài ctx có thể truyền trực tiếp các thuộc tính của ngữ cảnh qua đối số từ khóa bổ sung ở bản nào?

- 3.10 chỉ liệt kê ctx=None, chưa có `**kwargs`.
- 3.11 hỗ trợ đặt thuộc tính ngữ cảnh bằng các đối số từ khóa bổ sung.

[Python 3.10](https://docs.python.org/3.10/library/decimal.html#decimal.localcontext) · `ch_1370276264cccd3d0e40`

> `decimal.localcontext(ctx=None)`

[Python 3.11](https://docs.python.org/3.11/library/decimal.html#decimal.localcontext) · `ch_f47eacfa98870c54b874`

> `decimal.localcontext(ctx=None, \*\*kwargs) Changed in version 3.11: localcontext() now supports setting context attributes through the use of keyword arguments.`

### 16 · subprocess.getoutput

So sánh chữ ký subprocess.getoutput trong Python 3.10 và 3.11. Hai tùy chọn encoding và errors có ở bản nào, có thể truyền theo vị trí không?

- 3.10 chỉ nhận cmd, không liệt kê encoding và errors.
- 3.11 có cả encoding và errors, sau dấu * nên chỉ truyền theo tên.

[Python 3.10](https://docs.python.org/3.10/library/subprocess.html#subprocess.getoutput) · `ch_5ea6b8a8bab186dd0ab9`

> `subprocess.getoutput(cmd)`

[Python 3.11](https://docs.python.org/3.11/library/subprocess.html#subprocess.getoutput) · `ch_1e71ca348a63717136ba`

> `subprocess.getoutput(cmd, *, encoding=None, errors=None)`

### 17 · concurrent.futures.TimeoutError

Tài liệu Python 3.10 mô tả khi nào phát sinh concurrent.futures.TimeoutError? Ở 3.11 tên này có quan hệ gì với TimeoutError dựng sẵn và có còn được khuyến nghị dùng không?

- 3.10 mô tả ngoại lệ phát sinh khi thao tác trên future vượt thời gian chờ đã cho.
- 3.11 ghi nhận đây là bí danh đã bị đánh dấu deprecated của TimeoutError dựng sẵn.

[Python 3.10](https://docs.python.org/3.10/library/concurrent.futures.html#concurrent.futures.TimeoutError) · `ch_cd70dee72aaeb0dd7ac0`

> `exception concurrent.futures.TimeoutError Raised when a future operation exceeds the given timeout.`

[Python 3.11](https://docs.python.org/3.11/library/concurrent.futures.html#concurrent.futures.TimeoutError) · `ch_379b6a07b17977922c04`

> `exception concurrent.futures.TimeoutError Changed in version 3.11: This class was made an alias of TimeoutError . exception concurrent.futures.TimeoutError A deprecated alias of TimeoutError , raised when a future operation exceeds the given timeout. Changed in version 3.11: This class was made an alias of TimeoutError .`

### 18 · warnings.catch_warnings

Khi chuyển từ Python 3.10 sang 3.11, chữ ký warnings.catch_warnings thêm các tham số nào ngoài record và module? Nêu rõ mỗi bản có những tham số nào.

- 3.10 chỉ có record và module.
- 3.11 giữ record, module và thêm action, category, lineno, append.

[Python 3.10](https://docs.python.org/3.10/library/warnings.html#warnings.catch_warnings) · `ch_7078450e1c77bc3d436f`

> `class warnings.catch_warnings(*, record=False, module=None)`

[Python 3.11](https://docs.python.org/3.11/library/warnings.html#warnings.catch_warnings) · `ch_4068715d62cd567ae088`

> `class warnings.catch_warnings(*, record=False, module=None, action=None, category=Warning, lineno=0, append=False)`

### 19 · dis.get_instructions

So sánh Python 3.10 với 3.11, dis.get_instructions có nhận show_caches và adaptive không? Nếu có, mặc định chúng bật hay tắt?

- 3.10 chưa liệt kê show_caches và adaptive.
- 3.11 nhận cả hai và mặc định đều là False.

[Python 3.10](https://docs.python.org/3.10/library/dis.html#dis.get_instructions) · `ch_e3117270fc0dfe1a6247`

> `dis.get_instructions(x, *, first_line=None)`

[Python 3.11](https://docs.python.org/3.11/library/dis.html#dis.get_instructions) · `ch_40a89b046f55c954c656`

> `dis.get_instructions(x, *, first_line=None, show_caches=False, adaptive=False)`

### 20 · traceback.TracebackException

Khi tạo traceback.TracebackException, chữ ký trong Python 3.10 và 3.11 có max_group_width và max_group_depth không? Nếu có, giá trị mặc định của từng tham số là bao nhiêu?

- 3.10 không có hai tham số này trong chữ ký.
- 3.11 có max_group_width=15 và max_group_depth=10.

[Python 3.10](https://docs.python.org/3.10/library/traceback.html#traceback.TracebackException) · `ch_0c8d90a1e9a32b711875`

> `class traceback.TracebackException(exc_type, exc_value, exc_traceback, *, limit=None, lookup_lines=True, capture_locals=False, compact=False)`

[Python 3.11](https://docs.python.org/3.11/library/traceback.html#traceback.TracebackException) · `ch_4e7d1c0da2c84dbdbb34`

> `class traceback.TracebackException(exc_type, exc_value, exc_traceback, *, limit=None, lookup_lines=True, capture_locals=False, compact=False, max_group_width=15, max_group_depth=10)`

## IV. Hỏi lại và từ chối

### 21 · Hỏi lại phiên bản

Hàm colorsys.rgb_to_hsv chuyển màu từ hệ nào sang hệ nào?

*Phiên bản chọn trên ứng dụng* — chưa chọn.

**Hỏi lại phiên bản** — Không có phiên bản được chọn hay nêu trong câu. Cần hỏi người dùng muốn 3.10 hay 3.11.

### 22 · Hỏi lại phiên bản

Trong Python 3.10, reprlib.repr khác hàm repr dựng sẵn ở điểm nào?

*Phiên bản chọn trên ứng dụng* — 3.11.

**Hỏi lại phiên bản** — Người dùng chọn 3.11 nhưng viết 3.10 trong câu. Cần xác nhận phiên bản.

### 23 · Ngoài phạm vi

Trên Python 3.9, platform.machine() trả gì khi không xác định được loại máy?

*Phiên bản chọn trên ứng dụng* — 3.9.

**Ngoài phạm vi** — Python 3.9 nằm ngoài phạm vi 3.10 và 3.11 của luồng RAG chính.

### 24 · Thiếu bằng chứng

Ứng dụng Python 3.11 trên máy mình đang chạy. Hãy cho biết con số chính xác mà threading.active_count() trả về trong tiến trình đó ngay lúc này.

*Phiên bản chọn trên ứng dụng* — 3.11.

**Thiếu bằng chứng** — Kho tài liệu mô tả API, không có trạng thái trực tiếp của tiến trình trên máy người hỏi. Không thể suy ra số luồng hiện thời.

[Đối chiếu chính sách cho câu 21–23](../../src/version_policy.py) · [Cấu hình RAG chính](../../config.json)

Câu 24 kiểm tra giới hạn của kho tĩnh. Tài liệu không quan sát tiến trình của người hỏi.

Sau khi duyệt, điểm đúng sai của đầu ra vẫn cần chấm riêng trên bản đã ẩn A/B/C.
