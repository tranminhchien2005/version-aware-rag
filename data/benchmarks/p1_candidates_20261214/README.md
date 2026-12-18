# P1 · Độ phủ ứng viên API ngày 14/12/2026

Mỗi lượt đạt ở mốc K khi URL đích, gồm cả phiên bản và neo API, xuất hiện trong K URL đầu tiên. Một API chỉ chiếm một vị trí. Phép đo diễn ra trước khi chọn đoạn và áp ngân sách token. Chưa tích hợp cách kết hợp mới vào truy xuất của ứng dụng.

[Bộ phát triển](questions.jsonl) được tạo tự động, chờ người duyệt. Có 12 nhu cầu thuộc 12 họ module khác các bộ P1 trước, mỗi nhu cầu có bản có dấu và bỏ dấu. Sáu nhu cầu dùng Python 3.10, sáu dùng 3.11. Sau khi xem kết quả phát triển, đã thêm phương án chọn theo dấu tiếng Việt rồi giữ nguyên khi chạy ba bộ kiểm tra chéo đã xem trước.

## Kết quả

| Cách tìm | Dev top 5 | Dev top 20 | Dev top 64 | Kiểm tra chéo top 5 | Top 20 | Top 64 |
|---|---:|---:|---:|---:|---:|---:|
| Từ khóa và điểm MiniLM | 5/24 | 6/24 | 9/24 | 22/64 | 25/64 | 27/64 |
| MiniLM theo đoạn tốt nhất | 3/24 | 4/24 | 8/24 | 16/64 | 23/64 | 23/64 |
| E5 theo phần giới thiệu | 3/24 | 3/24 | 6/24 | 8/64 | 13/64 | 17/64 |
| Kết hợp cả ba | 6/24 | 9/24 | 12/24 | 25/64 | 31/64 | 38/64 |
| Kết hợp có chọn lọc | 8/24 | 10/24 | 13/24 | 29/64 | 32/64 | 38/64 |

Nhánh từ khóa dùng `DefinitionIndex.candidates` với điểm MiniLM của câu gốc. MiniLM riêng lấy điểm cao nhất của các đoạn thuộc cùng URL. E5 dùng chỉ mục [phần giới thiệu API](../p1_discovery/E5.md). Mỗi nhánh lọc phiên bản trước khi cắt 64 URL. Khi kết hợp, mỗi URL nhận tổng điểm 1/(10 + hạng) từ các danh sách có chứa nó. Quy tắc chọn lọc dùng kết quả kết hợp cho câu có dấu, giữ nhánh từ khóa cho câu không dấu. Tất cả nhánh đều được tính để so sánh.

Ở top 5, ba nhóm kiểm tra chéo lần lượt tăng từ 12 lên 13/16 ở nhóm chuyển giao, từ 8 lên 10/24 ở nhóm họ module cũ và từ 2 lên 6/24 ở nhóm họ module mới. Vẫn còn 26/64 lượt thiếu API đích trong top 64. Trên bộ phát triển, cả hai nhánh vector riêng đều trượt toàn bộ 12 lượt không dấu ở top 64.

Để đối chiếu, truy xuất B với `vi_contiguous_v1` lấy đủ ID ở 4/24 lượt phát triển và 17/64 lượt kiểm tra chéo. Đây là số đo của cấu hình cũ. Cần đo lại sau khi ghép ứng viên vào ngữ cảnh trước khi kết luận về hiệu quả trả lời.

## Chạy lại

Dùng môi trường có MiniLM và chỉ mục E5 đã tạo. Không cần Gemini.

```powershell
$env:HF_HUB_OFFLINE = '1'
.venv\Scripts\python.exe -m scripts.evaluate.evaluate_api_candidates --include-transfer
```

Bỏ `--include-transfer` để chỉ đo tập phát triển. [Kết quả từng câu](metrics.json) có hạng, mã băm bộ câu, thông tin mô hình và phiên bản corpus. Hạng trống nghĩa là không tìm thấy trong 64 URL đầu. Danh sách chi tiết nằm trong `results/experiments/runs/p1_candidates_20261214/` trên máy phát triển.
