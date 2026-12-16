# P1.3 · Thư viện chuẩn Python 3.10 đến 3.12

Ngày 15/12/2026, cả 36 ca tích hợp và 778 bài kiểm thử hồi quy đều đạt. Đã thử chuyển từ kho này sang kho sáu mô đun rồi về kho gốc trên Streamlit. Đã chạy A/B/C với truy xuất thật và phản hồi giả lập cho câu so sánh `pathlib.Path.glob` giữa 3.10 và 3.12.

Trong **Tra cứu nguồn**, bật **Thử kho Python 3.10 – 3.12** và để **Dùng kho rút gọn 6 mô đun** ở trạng thái tắt. Chọn **3.12**, nhập `random.binomialvariate` rồi tìm nguồn. Chuyển sang **So sánh 3.11 và 3.12** và nhập `pathlib.Path.glob` để đối chiếu tham số `case_sensitive`. Tra cứu nguồn chạy cục bộ.

| Phiên bản | Trang HTML | Đoạn |
| --- | ---: | ---: |
| 3.10 | 312 | 29.278 |
| 3.11 | 318 | 30.628 |
| [3.12](pages_312.md) | 320 | 31.374 |
| Tổng | 950 | 91.280 |

Hai phiên bản cũ lấy các trang trong thư mục `library/` của kho gốc. Bản 3.12 lấy toàn bộ HTML trong thư mục này từ [gói tài liệu Python](https://docs.python.org/3.12/download.html). Số trang bao gồm mục lục, trang nhóm và ghi chú về mô đun đã bị gỡ. Kho này không bao gồm HOWTO. Thiếu nguồn trong một phiên bản chưa đủ để kết luận API không tồn tại.

## Dựng lại từ thư mục dự án

Cần có kho gốc, mô hình MiniLM và bản ZIP đúng SHA-256 trong [mã dựng kho](../../../scripts/build/build_stdlib.py). Lần đầu, chương trình tải ZIP nếu chưa có. Nếu nhà phát hành thay gói, dùng lại bản ZIP đã lưu ở `data/corpus/p13_stdlib/stdlib.zip`. Các tệp trung gian và ZIP được giữ trên máy. Hai lệnh kiểm tra có thể chạy riêng mà không cần dựng lại.

```powershell
.\.venv\Scripts\python.exe -m scripts.build.build_stdlib
.\.venv\Scripts\python.exe -m scripts.audit.audit_stdlib
.\.venv\Scripts\python.exe -m scripts.audit.check_p13 --stdlib
```

[Kiểm tra dữ liệu](audit.json) đối chiếu tệp nguồn, đoạn cha, thứ tự vector và bốn mã băm của kho gốc với mốc P1 ngày 15/12. [Thông tin chỉ mục](snapshot.json) ghi nhận số trang, số đoạn và phiên bản kho.

[Kiểm tra tích hợp](checks.json) gồm 12 câu đơn, 16 câu so sánh có nguồn hai phía và 8 ca xử lý phiên bản hoặc thiếu nguồn. Bộ kiểm tra chạy truy xuất thật và giả lập sinh câu trả lời cùng kiểm chứng. B và C phải dùng cùng bằng chứng và bản nháp. A tìm trong kho chung. Kết quả này chưa đo độ chính xác của Gemini.
