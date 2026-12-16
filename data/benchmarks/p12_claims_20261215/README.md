# P1.2 · Đối chiếu từng ý và lý do từ chối

Ngày 15/12/2026. Trong **Hỏi đáp tài liệu** hoặc **Lịch sử hỏi đáp**, mở **Đối chiếu từng ý** dưới kết quả. A và B hiển thị các đoạn do bản trả lời dẫn và ghi “Chưa kiểm chứng”. C hiển thị các đoạn mà bộ kiểm chứng chọn, kết luận, lý do và phiên bản áp dụng. Dấu “Có căn cứ” là kết quả tự động.

Nếu C từ chối, ứng dụng giữ phần giải thích và cho xem các đoạn liên quan. Nội dung nhận định bị từ chối không được đưa ra làm câu trả lời. Thiếu một vế so sánh được báo riêng. Khi lỗi dịch vụ, giao diện giữ thông tin bước gặp lỗi và thao tác thử lại nếu có. Lượt lưu cũ thiếu dữ liệu được hiển thị theo thông tin còn lại.

## Ví dụ

Một nhận định về `math.gcd` nêu kết quả khi có ít nhất một đối số khác không. Trong kho Python 3.11, đoạn đầu kết thúc ngay sau từ “largest”. Đoạn kế tiếp mới xác định đó là số nguyên dương lớn nhất **là ước của mọi đối số**. Nếu C chỉ chọn đoạn đầu, kết quả chuyển thành “Chưa đủ bằng chứng”. Người đọc có thể xem đoạn kế tiếp được đánh dấu là còn thiếu.

## Phạm vi quy tắc

- Quy tắc mới chỉ xét khi C ban đầu đánh giá có căn cứ, nhận định mở đầu bằng một tên API đầy đủ và trong ngữ cảnh có mục của API đó đúng phiên bản. Nếu toàn bộ nguồn được chọn thuộc mô đun khác và không nhắc tới API, C không xác nhận đủ căn cứ.
- Với nhận định có từ chỉ điều kiện, kiểm tra câu tiếng Anh mở đầu bằng “If” bị ngắt giữa hai đoạn và đoạn sau bắt đầu bằng chữ thường. Hai đoạn phải có vị trí nối tiếp, cùng phiên bản, URL, tài liệu, mã mục và SHA-256 nguồn. Chỉ đề xuất đoạn có sẵn trong ngữ cảnh. Không thêm ID vào danh sách nguồn đã trích, không sửa nháp B và không gọi lại mô hình.
- Quy tắc dựa trên hình thức câu. Có thể bỏ sót điều kiện viết cách khác hoặc chặn nhầm nếu một đoạn có nhiều câu điều kiện. Quy tắc mô đun chưa đánh giá được tất cả quan hệ giữa các API. Các trường hợp này vẫn cần người đọc đối chiếu.

## Kiểm tra ngoại tuyến

[24 hồ sơ kiểm tra](checks.json) dùng đoạn thật trong corpus và nhận định dựng sẵn. Mỗi API có một ca đúng và một biến thể lỗi. Phản hồi giả lập của bộ kiểm chứng luôn đồng ý với toàn bộ nhận định để đo khả năng chặn lỗi của các quy tắc trong C. Không gọi Gemini. Không dùng các ca này để ước tính độ chính xác trên câu hỏi người dùng.

| Biến thể | API | Ca đúng được giữ | Ca lỗi bị chặn |
|---|---|---:|---:|
| Thiếu đoạn kết của câu điều kiện | math.gcd, itertools.groupby, collections.ChainMap | 3/3 | 3/3 |
| Dẫn sai phiên bản | random.choice, os.getcwd, pathlib.Path.is_dir | 3/3 | 3/3 |
| Thiếu vế Python 3.11 | shutil.copyfile, statistics.mean, re.escape | 3/3 | 3/3 |
| Dẫn sang mô đun khác | bisect.bisect_left, datetime.date.today, functools.reduce | 3/3 | 3/3 |

Kiểm tra phiên bản và thiếu vế so sánh đã có sẵn. Hai nhóm còn lại kiểm tra quy tắc mới. Mỗi lượt đều đối chiếu nháp B trước và sau, nguồn đầu vào và toàn bộ ID do C trả về.

Chạy lại từ thư mục gốc với kho đoạn cục bộ.

```powershell
.venv\Scripts\python.exe -m scripts.audit.check_claim_review
.venv\Scripts\python.exe -m unittest tests.test_claim_review
```
