# P1.4 ngày 17/12/2026 · Vì sao C đúng 37 trên 48 câu?

**B và C cùng trả lời đúng 37 câu (77,08%).** B trả lời sai 3 câu. C phát hiện 2 trong số đó và từ chối, giữ nguyên 37 câu đúng. Với người dùng, lợi ích quan sát được là giảm số câu trả lời sai từ 3 xuống 1. Đổi lại, số câu bị từ chối tăng từ 7 lên 9.

Đây là lượt có nhiều câu đúng hơn trong hai lần chạy. AI chấm sơ bộ từng câu dựa trên ý chuẩn của [48 câu đã duyệt](../../../data/benchmarks/p14_48_20261215/approved/questions.jsonl), có biết cấu hình và chưa có người xác nhận điểm mới. [Kết quả đã duyệt ngày 15/12](../p14_20261215/BAO_CAO.md) được giữ nguyên để người đọc đối chiếu.

## Mỗi cấu hình xử lý 48 câu ra sao?

| Kết quả ngày 17/12 | A · Kho chung | B · Lọc phiên bản | C · Kiểm chứng B |
|---|---:|---:|---:|
| Đúng và đủ | 31 | 37 | 37 |
| Trả lời sai hoặc thiếu ý | 3 | 3 | 1 |
| Từ chối vì thiếu nguồn | 11 | 7 | 7 |
| Từ chối sau khi phát hiện nháp sai | 0 | 0 | 2 |
| Lỗi 503 | 2 | 1 | 1 |
| Mã trích dẫn không hợp lệ | 1 | 0 | 0 |
| **Tổng** | **48** | **48** | **48** |
| Đúng trên toàn bộ đề | 31/48 (64,58%) | 37/48 (77,08%) | 37/48 (77,08%) |
| Đúng khi đã trả lời | 31/34 (91,18%) | 37/40 (92,50%) | 37/38 (97,37%) |

Mỗi câu được xếp vào đúng một nhóm kết quả. Trả lời đúng đòi hỏi đủ các ý được hỏi, đúng phiên bản và không thêm chi tiết sai. Lỗi và từ chối đều mất điểm vì cả 48 câu đều có đáp án. Chỉ số 97,37% chỉ áp dụng cho 38 câu C đã trả lời. Xem [kết quả từng câu](metrics.json).

## Phân tích 11 câu C mất điểm

### 7 câu không tìm đủ nguồn

Cả 7 đều thuộc nhóm hỏi bằng mô tả. Người hỏi cho biết công việc cần làm và tên mô đun, nhưng chưa biết tên hàm. Kiểm tra 5 đoạn truy xuất cho từng câu cho thấy hai kiểu nhầm lẫn.

| Hiện tượng | Câu và API cần tìm | Ví dụ quan sát được |
|---|---|---|
| Không có đoạn nào từ mô đun cần tìm | p1_05 · readline.get_current_history_length, p1_07 · quopri.decodestring, p1_08 · tty.setraw, p1_15 · marshal.loads | Với p1_15, cả 5 đoạn đều mô tả kiểu bytes. Không đoạn nào giải thích việc bỏ qua byte thừa của marshal.loads. |
| Có đoạn của mô đun nhưng thiếu phần mô tả hàm hoặc phương thức | p1_04 · grp.getgrgid, p1_10 · poplib.POP3.stat, p1_11 · selectors.BaseSelector.get_map | Với p1_10, cả 5 đoạn đều từ poplib nhưng không đủ để xác nhận POP3.stat trả số thư trước, kích thước hộp thư sau. |

Tài liệu chuẩn có trong kho. Vấn đề nằm ở việc chọn đoạn đưa cho mô hình. C dùng lại nguồn của B nên không tự tìm thêm đoạn còn thiếu.

### 2 câu C ngăn được câu trả lời sai

- **p1_01** hỏi cách nhận biết token terminal. B chọn ISEOF, hàm chỉ nhận biết dấu hết đầu vào. Hàm cần tìm là ISTERMINAL.
- **p1_43** hỏi mục đích tham số state. B nêu dãy 0, 1, 2 và điều kiện dừng, nhưng bỏ sót việc lấy lần lượt từng gợi ý hoàn thành cho text.

C từ chối hai nháp này mà chưa sinh đáp án thay thế. Hai trường hợp đã được dùng để xây quy tắc kiểm chứng, nên kết quả cho thấy bản sửa xử lý được lỗi cũ. Cần bộ câu hỏi mới để đo khả năng áp dụng cho API khác.

### 1 câu gặp lỗi dịch vụ

Ở p1_26 về venv.EnvBuilder, Gemini báo quá tải khi B sinh câu trả lời. Sau 4 lần gọi, B vẫn chưa có nháp. C ghi lại cùng lỗi và không gọi thêm dịch vụ. Vì vậy hai bản ghi 503 của B và C ở đây thuộc cùng một lần xử lý.

### 1 câu sai vẫn đến người dùng

Ở p1_38, B nêu đúng cấu trúc trả về của ssl.get_default_verify_paths nhưng nhầm điều kiện nhận None. [Tài liệu Python 3.12](https://docs.python.org/3.12/library/ssl.html#ssl.get_default_verify_paths) phân biệt đường dẫn đã phân giải cafile, capath với đường dẫn cố định openssl_cafile, openssl_capath. B gán điều kiện không tồn tại của nhóm đầu cho nhóm sau. C chấp nhận chi tiết sai này.

## So sánh hai lượt chạy

| Chỉ số | 15/12 · Đã duyệt | 17/12 · AI chấm sơ bộ |
|---|---:|---:|
| Câu đúng A / B / C | 30 / 33 / 31 | 31 / 37 / 37 |
| Tổng bản ghi kết thúc bằng 503, gồm lỗi B chuyển sang C | 17 | 4 |
| Số bước kết thúc bằng 503 sau khi bỏ trùng | 11 | 3 |
| 503 phát sinh riêng ở bước kiểm chứng | 2 | 0 |
| Thời gian trung bình của C, gồm B | 28,28 giây | 31,27 giây |

Trong 7 câu C chuyển từ lỗi 503 sang trả lời đúng, 6 câu trước đây lỗi ở B và 1 câu lỗi ở bước kiểm chứng. Chiều ngược lại, p1_38 lần trước đúng, lần này sai. C tăng ròng 6 câu đúng. Việc chặn 2 nháp sai làm giảm số câu trả lời sai nhưng không trực tiếp tạo thêm điểm.

Hai lượt dùng cùng bộ đề, kho P1.3 stdlib, cấu hình truy xuất và Gemini 3.5 Flash-Lite. Prompt thay đổi, số lần gọi tối đa cho mỗi bước tăng từ 3 lên 4 và mức tải dịch vụ có thể khác nhau. Không thể tách riêng tác động của từng thay đổi từ hai lượt này. Mã nguồn của [lượt đo](https://github.com/tranminhchien2005/version-aware-rag/commit/6fc11c30ef546eed67c920e462ebffb83b5b7957) và mã định danh dữ liệu trong [bảng điểm](metrics.json) giúp đối chiếu phiên bản.
