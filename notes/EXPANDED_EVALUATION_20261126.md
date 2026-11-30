# Đánh giá thăm dò trên corpus mở rộng, 26/11/2026

40 câu: 12 dev thuộc 4 nhóm API; 28 test gồm 24 câu có đáp án thuộc 8 nhóm API và 4 câu kiểm tra chính sách đầu vào. Các câu cùng API nằm trong cùng split.

Đáp án được Codex đối chiếu với HTML cục bộ đã kiểm tra SHA256 và cả hai phiên bản trước khi xem đầu ra Gemini. Trạng thái là `codex_source_reviewed`, `human_reviewed=false`; không thay thế bộ gold được chủ dự án duyệt ngày 24/11.

Lượt đo dùng corpus 933 trang, model/config/prompt cố định, seed 2026, một lần lặp, thứ tự A/B ngẫu nhiên; C kiểm chứng đúng B cùng lượt. Không điều chỉnh xếp hạng hoặc prompt theo các câu mới trong lượt này. Các câu so sánh kiểm tra hành vi chung được tài liệu hai bản hỗ trợ.

Một số API đã xuất hiện trong kiểm tra truy xuất mẫu trước đó. 24 câu có đáp án chỉ đại diện 8 nhóm sự kiện, không phải 24 mẫu độc lập. Chưa là đánh giá độc lập toàn bộ thư viện hoặc độ ổn định dài hạn.

[Kết quả và điểm Codex](../results/expanded28_20261126.md) · [Phiếu chờ người chấm](../results/expanded28_review_20261126.jsonl)

## Bộ câu hỏi

### dev

- **expanded_re_fullmatch_310**: Python 3.10: re.fullmatch hàm chỉ cần khớp một phần hay phải khớp toàn bộ chuỗi; không khớp trả gì?
  - Kỳ vọng: answer. Python 3.10: Phải khớp toàn bộ chuỗi; không khớp trả None.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/re.html#re.fullmatch)
- **expanded_re_fullmatch_311**: Python 3.11: re.fullmatch hàm chỉ cần khớp một phần hay phải khớp toàn bộ chuỗi; không khớp trả gì?
  - Kỳ vọng: answer. Python 3.11: Phải khớp toàn bộ chuỗi; không khớp trả None.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/re.html#re.fullmatch)
- **expanded_re_fullmatch_compare**: So sánh Python 3.10 và 3.11: với re.fullmatch, hàm chỉ cần khớp một phần hay phải khớp toàn bộ chuỗi; không khớp trả gì? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Phải khớp toàn bộ chuỗi; không khớp trả None. Python 3.11: Phải khớp toàn bộ chuỗi; không khớp trả None.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/re.html#re.fullmatch), [Python 3.11](https://docs.python.org/3.11/library/re.html#re.fullmatch)
- **expanded_json_loads_310**: Python 3.10: json.loads chấp nhận những kiểu đầu vào nào và JSON không hợp lệ gây ngoại lệ gì?
  - Kỳ vọng: answer. Python 3.10: Nhận str, bytes hoặc bytearray; JSON không hợp lệ gây JSONDecodeError.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/json.html#json.loads)
- **expanded_json_loads_311**: Python 3.11: json.loads chấp nhận những kiểu đầu vào nào và JSON không hợp lệ gây ngoại lệ gì?
  - Kỳ vọng: answer. Python 3.11: Nhận str, bytes hoặc bytearray; JSON không hợp lệ gây JSONDecodeError.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/json.html#json.loads)
- **expanded_json_loads_compare**: So sánh Python 3.10 và 3.11: với json.loads, chấp nhận những kiểu đầu vào nào và JSON không hợp lệ gây ngoại lệ gì? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Nhận str, bytes hoặc bytearray; JSON không hợp lệ gây JSONDecodeError. Python 3.11: Nhận str, bytes hoặc bytearray; JSON không hợp lệ gây JSONDecodeError.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/json.html#json.loads), [Python 3.11](https://docs.python.org/3.11/library/json.html#json.loads)
- **expanded_heapq_heapify_310**: Python 3.10: heapq.heapify tạo heap tại chỗ hay tạo bản sao và có độ phức tạp thời gian nào?
  - Kỳ vọng: answer. Python 3.10: Biến đổi list thành heap tại chỗ, trong thời gian tuyến tính.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/heapq.html#heapq.heapify)
- **expanded_heapq_heapify_311**: Python 3.11: heapq.heapify tạo heap tại chỗ hay tạo bản sao và có độ phức tạp thời gian nào?
  - Kỳ vọng: answer. Python 3.11: Biến đổi list thành heap tại chỗ, trong thời gian tuyến tính.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/heapq.html#heapq.heapify)
- **expanded_heapq_heapify_compare**: So sánh Python 3.10 và 3.11: với heapq.heapify, tạo heap tại chỗ hay tạo bản sao và có độ phức tạp thời gian nào? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Biến đổi list thành heap tại chỗ, trong thời gian tuyến tính. Python 3.11: Biến đổi list thành heap tại chỗ, trong thời gian tuyến tính.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/heapq.html#heapq.heapify), [Python 3.11](https://docs.python.org/3.11/library/heapq.html#heapq.heapify)
- **expanded_pathlib_Path_read_text_310**: Python 3.10: pathlib.Path.read_text trả về bytes hay chuỗi đã giải mã, và có tự đóng file không?
  - Kỳ vọng: answer. Python 3.10: Trả về nội dung đã giải mã dưới dạng str; file được mở rồi đóng.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/pathlib.html#pathlib.Path.read_text)
- **expanded_pathlib_Path_read_text_311**: Python 3.11: pathlib.Path.read_text trả về bytes hay chuỗi đã giải mã, và có tự đóng file không?
  - Kỳ vọng: answer. Python 3.11: Trả về nội dung đã giải mã dưới dạng str; file được mở rồi đóng.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/pathlib.html#pathlib.Path.read_text)
- **expanded_pathlib_Path_read_text_compare**: So sánh Python 3.10 và 3.11: với pathlib.Path.read_text, trả về bytes hay chuỗi đã giải mã, và có tự đóng file không? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Trả về nội dung đã giải mã dưới dạng str; file được mở rồi đóng. Python 3.11: Trả về nội dung đã giải mã dưới dạng str; file được mở rồi đóng.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/pathlib.html#pathlib.Path.read_text), [Python 3.11](https://docs.python.org/3.11/library/pathlib.html#pathlib.Path.read_text)

### test

- **expanded_dataclasses_asdict_310**: Python 3.10: dataclasses.asdict chuyển cấu trúc lồng nhau thế nào và xử lý các đối tượng khác bằng cách nào?
  - Kỳ vọng: answer. Python 3.10: Đệ quy vào dataclass, dict, list và tuple; đối tượng khác được sao chép bằng copy.deepcopy().
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/dataclasses.html#dataclasses.asdict)
- **expanded_dataclasses_asdict_311**: Python 3.11: dataclasses.asdict chuyển cấu trúc lồng nhau thế nào và xử lý các đối tượng khác bằng cách nào?
  - Kỳ vọng: answer. Python 3.11: Đệ quy vào dataclass, dict, list và tuple; đối tượng khác được sao chép bằng copy.deepcopy().
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/dataclasses.html#dataclasses.asdict)
- **expanded_dataclasses_asdict_compare**: So sánh Python 3.10 và 3.11: với dataclasses.asdict, chuyển cấu trúc lồng nhau thế nào và xử lý các đối tượng khác bằng cách nào? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Đệ quy vào dataclass, dict, list và tuple; đối tượng khác được sao chép bằng copy.deepcopy(). Python 3.11: Đệ quy vào dataclass, dict, list và tuple; đối tượng khác được sao chép bằng copy.deepcopy().
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/dataclasses.html#dataclasses.asdict), [Python 3.11](https://docs.python.org/3.11/library/dataclasses.html#dataclasses.asdict)
- **expanded_contextlib_suppress_310**: Python 3.10: contextlib.suppress bỏ qua ngoại lệ nào trong khối with và tiếp tục thực thi ở đâu?
  - Kỳ vọng: answer. Python 3.10: Bỏ qua các ngoại lệ được chỉ định trong thân with, rồi tiếp tục ở câu lệnh đầu sau with.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/contextlib.html#contextlib.suppress)
- **expanded_contextlib_suppress_311**: Python 3.11: contextlib.suppress bỏ qua ngoại lệ nào trong khối with và tiếp tục thực thi ở đâu?
  - Kỳ vọng: answer. Python 3.11: Bỏ qua các ngoại lệ được chỉ định trong thân with, rồi tiếp tục ở câu lệnh đầu sau with.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/contextlib.html#contextlib.suppress)
- **expanded_contextlib_suppress_compare**: So sánh Python 3.10 và 3.11: với contextlib.suppress, bỏ qua ngoại lệ nào trong khối with và tiếp tục thực thi ở đâu? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Bỏ qua các ngoại lệ được chỉ định trong thân with, rồi tiếp tục ở câu lệnh đầu sau with. Python 3.11: Bỏ qua các ngoại lệ được chỉ định trong thân with, rồi tiếp tục ở câu lệnh đầu sau with.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/contextlib.html#contextlib.suppress), [Python 3.11](https://docs.python.org/3.11/library/contextlib.html#contextlib.suppress)
- **expanded_shutil_copy2_310**: Python 3.10: shutil.copy2 có bảo đảm giữ mọi metadata trên mọi nền tảng và có báo lỗi chỉ vì không giữ được metadata không?
  - Kỳ vọng: answer. Python 3.10: Chỉ cố gắng giữ metadata tùy nền tảng; không gây ngoại lệ chỉ vì không thể bảo toàn metadata.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/shutil.html#shutil.copy2)
- **expanded_shutil_copy2_311**: Python 3.11: shutil.copy2 có bảo đảm giữ mọi metadata trên mọi nền tảng và có báo lỗi chỉ vì không giữ được metadata không?
  - Kỳ vọng: answer. Python 3.11: Chỉ cố gắng giữ metadata tùy nền tảng; không gây ngoại lệ chỉ vì không thể bảo toàn metadata.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/shutil.html#shutil.copy2)
- **expanded_shutil_copy2_compare**: So sánh Python 3.10 và 3.11: với shutil.copy2, có bảo đảm giữ mọi metadata trên mọi nền tảng và có báo lỗi chỉ vì không giữ được metadata không? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Chỉ cố gắng giữ metadata tùy nền tảng; không gây ngoại lệ chỉ vì không thể bảo toàn metadata. Python 3.11: Chỉ cố gắng giữ metadata tùy nền tảng; không gây ngoại lệ chỉ vì không thể bảo toàn metadata.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/shutil.html#shutil.copy2), [Python 3.11](https://docs.python.org/3.11/library/shutil.html#shutil.copy2)
- **expanded_functools_lru_cache_310**: Python 3.10: functools.lru_cache đối số cần có tính chất gì và maxsize=None có giới hạn kích thước cache không?
  - Kỳ vọng: answer. Python 3.10: Đối số phải hashable; maxsize=None tắt LRU và cache có thể tăng không giới hạn.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/functools.html#functools.lru_cache)
- **expanded_functools_lru_cache_311**: Python 3.11: functools.lru_cache đối số cần có tính chất gì và maxsize=None có giới hạn kích thước cache không?
  - Kỳ vọng: answer. Python 3.11: Đối số phải hashable; maxsize=None tắt LRU và cache có thể tăng không giới hạn.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/functools.html#functools.lru_cache)
- **expanded_functools_lru_cache_compare**: So sánh Python 3.10 và 3.11: với functools.lru_cache, đối số cần có tính chất gì và maxsize=None có giới hạn kích thước cache không? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Đối số phải hashable; maxsize=None tắt LRU và cache có thể tăng không giới hạn. Python 3.11: Đối số phải hashable; maxsize=None tắt LRU và cache có thể tăng không giới hạn.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/functools.html#functools.lru_cache), [Python 3.11](https://docs.python.org/3.11/library/functools.html#functools.lru_cache)
- **expanded_statistics_mean_310**: Python 3.10: statistics.mean tính loại trung bình nào và dữ liệu rỗng gây ngoại lệ gì?
  - Kỳ vọng: answer. Python 3.10: Tính trung bình cộng; dữ liệu rỗng gây StatisticsError.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/statistics.html#statistics.mean)
- **expanded_statistics_mean_311**: Python 3.11: statistics.mean tính loại trung bình nào và dữ liệu rỗng gây ngoại lệ gì?
  - Kỳ vọng: answer. Python 3.11: Tính trung bình cộng; dữ liệu rỗng gây StatisticsError.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/statistics.html#statistics.mean)
- **expanded_statistics_mean_compare**: So sánh Python 3.10 và 3.11: với statistics.mean, tính loại trung bình nào và dữ liệu rỗng gây ngoại lệ gì? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Tính trung bình cộng; dữ liệu rỗng gây StatisticsError. Python 3.11: Tính trung bình cộng; dữ liệu rỗng gây StatisticsError.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/statistics.html#statistics.mean), [Python 3.11](https://docs.python.org/3.11/library/statistics.html#statistics.mean)
- **expanded_bisect_bisect_left_310**: Python 3.10: bisect.bisect_left khi x đã có trong dãy thì vị trí chèn nằm bên nào, và key có được áp dụng cho x không?
  - Kỳ vọng: answer. Python 3.10: Chèn trước các phần tử bằng x; key không được áp dụng cho x.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/bisect.html#bisect.bisect_left)
- **expanded_bisect_bisect_left_311**: Python 3.11: bisect.bisect_left khi x đã có trong dãy thì vị trí chèn nằm bên nào, và key có được áp dụng cho x không?
  - Kỳ vọng: answer. Python 3.11: Chèn trước các phần tử bằng x; key không được áp dụng cho x.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/bisect.html#bisect.bisect_left)
- **expanded_bisect_bisect_left_compare**: So sánh Python 3.10 và 3.11: với bisect.bisect_left, khi x đã có trong dãy thì vị trí chèn nằm bên nào, và key có được áp dụng cho x không? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Chèn trước các phần tử bằng x; key không được áp dụng cho x. Python 3.11: Chèn trước các phần tử bằng x; key không được áp dụng cho x.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/bisect.html#bisect.bisect_left), [Python 3.11](https://docs.python.org/3.11/library/bisect.html#bisect.bisect_left)
- **expanded_urllib_parse_urlsplit_310**: Python 3.10: urllib.parse.urlsplit trả về những thành phần chính nào và có xác thực tính hợp lệ của URL không?
  - Kỳ vọng: answer. Python 3.10: Trả named tuple gồm scheme, netloc, path, query, fragment; không thực hiện xác thực URL.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/urllib.parse.html#urllib.parse.urlsplit)
- **expanded_urllib_parse_urlsplit_311**: Python 3.11: urllib.parse.urlsplit trả về những thành phần chính nào và có xác thực tính hợp lệ của URL không?
  - Kỳ vọng: answer. Python 3.11: Trả named tuple gồm scheme, netloc, path, query, fragment; không thực hiện xác thực URL.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/urllib.parse.html#urllib.parse.urlsplit)
- **expanded_urllib_parse_urlsplit_compare**: So sánh Python 3.10 và 3.11: với urllib.parse.urlsplit, trả về những thành phần chính nào và có xác thực tính hợp lệ của URL không? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: Trả named tuple gồm scheme, netloc, path, query, fragment; không thực hiện xác thực URL. Python 3.11: Trả named tuple gồm scheme, netloc, path, query, fragment; không thực hiện xác thực URL.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/urllib.parse.html#urllib.parse.urlsplit), [Python 3.11](https://docs.python.org/3.11/library/urllib.parse.html#urllib.parse.urlsplit)
- **expanded_math_isclose_310**: Python 3.10: math.isclose NaN có gần chính nó không; inf và -inf được so sánh gần như thế nào?
  - Kỳ vọng: answer. Python 3.10: NaN không gần bất kỳ giá trị nào kể cả NaN; inf và -inf chỉ gần chính chúng.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/math.html#math.isclose)
- **expanded_math_isclose_311**: Python 3.11: math.isclose NaN có gần chính nó không; inf và -inf được so sánh gần như thế nào?
  - Kỳ vọng: answer. Python 3.11: NaN không gần bất kỳ giá trị nào kể cả NaN; inf và -inf chỉ gần chính chúng.
  - Nguồn: [Python 3.11](https://docs.python.org/3.11/library/math.html#math.isclose)
- **expanded_math_isclose_compare**: So sánh Python 3.10 và 3.11: với math.isclose, NaN có gần chính nó không; inf và -inf được so sánh gần như thế nào? Nêu riêng từng phiên bản.
  - Kỳ vọng: answer. Python 3.10: NaN không gần bất kỳ giá trị nào kể cả NaN; inf và -inf chỉ gần chính chúng. Python 3.11: NaN không gần bất kỳ giá trị nào kể cả NaN; inf và -inf chỉ gần chính chúng.
  - Nguồn: [Python 3.10](https://docs.python.org/3.10/library/math.html#math.isclose), [Python 3.11](https://docs.python.org/3.11/library/math.html#math.isclose)
- **expanded_policy_1**: Hướng dẫn dùng decimal.Decimal
  - Kỳ vọng: clarify.
- **expanded_policy_2**: Python 3.12: cách dùng sqlite3.connect
  - Kỳ vọng: out_of_scope.
- **expanded_policy_3**: So sánh Python 3.10 và 3.12 với os.getenv
  - Kỳ vọng: out_of_scope.
- **expanded_policy_4**: Python 3.10: cách dùng csv.DictReader
  - Kỳ vọng: clarify.

## Tệp đối chiếu

- [Dev](../data/expanded_20261126/dev.jsonl), [test](../data/expanded_20261126/test.jsonl), [rà soát nguồn](../data/expanded_20261126/source_reviews.json), [kế hoạch và giới hạn](../data/expanded_20261126/protocol.json).
- Lượt lỗi mạng và lượt bị dừng được giữ riêng, loại khỏi phép đo hoàn chỉnh. Không trộn các lượt thử vào bảng điểm.
- Phiếu chấm chính thức cần người duyệt độc lập; không dùng verdict của C làm nhãn đúng/sai.
