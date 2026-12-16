# P1.3 · Kho thử nghiệm Python 3.10, 3.11 và 3.12

Nếu đã cài [kho thư viện chuẩn 950 trang](../p13_stdlib/README.md), bật thêm **Dùng kho rút gọn 6 mô đun** để tái hiện bản thử này.

Ngày 15/12/2026. Trong **Hỏi đáp tài liệu** hoặc **Tra cứu nguồn**, bật **Thử kho Python 3.10 – 3.12**. Chọn một phiên bản hoặc một cặp. Tắt công tắc để quay lại kho gốc 3.10 và 3.11. Đổi kho xóa kết quả đang hiển thị và đặt lại ô chọn phiên bản. Lịch sử đã lưu được giữ nguyên.

## Phạm vi

| Python | Trang | Đoạn | Mô đun |
|---|---:|---:|---|
| 3.10 | 5 | 910 | itertools, json, math, pathlib, statistics |
| 3.11 | 6 | 957 | Năm mô đun trên và tomllib |
| 3.12 | 6 | 1.043 | Năm mô đun trên và tomllib |
| Tổng | 17 | 2.910 | |

Kho dùng bản sao 11 trang HTML từ kho chính, bổ sung sáu trang từ docs.python.org cho 3.12. [Danh sách nguồn](data/corpus/manifest.json) ghi URL, phiên bản, đường dẫn HTML, thời điểm lấy và SHA-256. [Tóm tắt chỉ mục](snapshot.json) ghi số đoạn và mã phiên bản. Kho chính vẫn dùng tệp cấu hình và chỉ mục riêng.

Ở A, truy xuất có thể lấy đoạn của phiên bản khác. B lọc theo phiên bản trước khi xếp hạng. C kiểm chứng trên đúng bản nháp và ngữ cảnh của B. Hệ thống yêu cầu chọn cặp khi câu hỏi nêu cả ba phiên bản. Nếu không có mục tương ứng cho tên API đầy đủ ở một bản, luồng hỏi đáp thử nghiệm có thể từ chối cả phép so sánh. Thiếu mục trong kho không chứng minh API chưa tồn tại.

## Thử trực tiếp

- **Tra cứu nguồn** · Chọn 3.12, nhập `itertools.batched`. Tra cứu theo tên API không gọi Gemini.
- **So sánh** · Chọn 3.11 và 3.12, nhập `pathlib.Path.glob` để đối chiếu chữ ký trong hai nguồn.
- **Thiếu tài liệu** · Chọn 3.10 và 3.12, nhập `tomllib.loads`. Tra cứu nguồn báo thiếu trang ở 3.10.

## Kiểm tra ngoại tuyến

[24 ca tích hợp](checks.json) gồm sáu ca 3.12 đơn, bốn ca cho mỗi cặp 3.10–3.11, 3.10–3.12, 3.11–3.12 và sáu ca chính sách. Kiểm tra trên chỉ mục thật, dùng phản hồi giả lập cho tạo câu trả lời và kiểm chứng. Các ca so sánh kiểm tra có đoạn của đúng API theo từng bản và kiểm tra riêng chữ ký `pathlib.Path.glob`. Kết quả không đo độ chính xác diễn giải của Gemini.

Đã thử chuyển kho trong Streamlit từ so sánh 3.11–3.12 sang 3.12 đơn, sau đó tắt thử nghiệm và tra lại `os.path.islink` ở kho gốc 3.11. Sau khi dựng, SHA-256 của cấu hình chính, kho đoạn, metadata chỉ mục và vector chính vẫn khớp mốc trước P1.3.

## Dựng lại khi cần

Dùng môi trường đã cài MiniLM và kho HTML chính. Các lệnh dưới đây ghi lại dữ liệu **trong thư mục thử nghiệm**. Nếu chưa có sáu trang 3.12, bước đầu cần mạng. Bước sau không dùng khóa Gemini.

```powershell
.venv\Scripts\python.exe -m scripts.build.build_p13
.venv\Scripts\python.exe -m scripts.audit.check_p13
.venv\Scripts\python.exe -m unittest tests.test_pilot_312
```

Công tắc dành cho ứng dụng cục bộ. Nó chỉ hiện khi có chỉ mục và hồ sơ 24 ca đạt khớp mã corpus. Trang độc lập **Hỏi đáp Python 3.12** vẫn được giữ lại.
