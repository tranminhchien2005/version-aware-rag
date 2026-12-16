# P1 · Tìm bằng chứng ở đoạn thứ ba của mục API

Ngày 15/12/2026. Bản thử `vi_api_detail_v1` kế thừa [xếp hạng theo hành vi](BEHAVIOR.md). Hai trường hợp thiếu nguồn ở B trong lần đo trước đều có thông tin nằm ở đoạn thứ ba. Đó là mô tả dữ liệu đầu vào và đầu ra của `json.loads` và giới hạn chỉ số âm của `itertools.islice`.

## Kết quả trên bốn bộ phát triển

| Chế độ | Đối chiếu | Xét đoạn thứ ba sau nhóm chính | Ưu tiên mô tả cho chữ ký bị cắt | Lượt mất nguồn so với đối chiếu |
|---|---:|---:|---:|---:|
| A | 68/82 | 68/82 | 68/82 | 0 |
| B | 80/82 | 81/82 | 82/82 | 0 |

Đủ nguồn nghĩa là lấy được trọn ít nhất một bộ ID bằng chứng chấp nhận được. B đạt 32/32, 12/12, 24/24 và 14/14 trên bốn bộ. Các câu này đã được xem khi thiết kế quy tắc. Chỉ số này chưa cho biết độ chính xác của câu trả lời hoặc khả năng áp dụng cho dữ liệu độc lập.

- Với `itertools.islice`, B lấy được đoạn về giá trị âm ở hạng 6, dùng tổng cộng 1.351 token.
- Với `json.loads`, [lần thử đầu](detail_metrics.json) cần 1.646 token nếu thêm phần mô tả sau năm đoạn chính. [Lần thử sau](detail_final_metrics.json) đưa mô tả lên hạng 5 thay cho chữ ký của `json.load`. B còn 1.344 token tính cho cả ngữ cảnh. Ở A, đoạn đầu của phiên bản cần tìm bị loại do vượt ngân sách, nên phần mô tả tương ứng cũng bị bỏ qua.

Đã đối chiếu 164 cặp kết quả với cùng câu khôi phục, cùng danh sách và thứ hạng ứng viên API, cùng giới hạn token. Danh sách ID đầu ra thay đổi ở 2 lượt A và 4 lượt B. Tổng token theo bộ mã hóa truy xuất giảm từ 114.561 xuống 114.529 ở A và từ 114.170 xuống 114.156 ở B. Mọi đoạn bổ sung được giữ đều có đoạn đầu cùng mục, cùng nguồn và phiên bản trong ngữ cảnh.

## Cách chọn đoạn

1. Giữ nguyên thứ tự các đoạn chính. Với đoạn đầu mục API, lần theo hai liên kết liên tiếp đã kiểm tra phiên bản, URL, mã nguồn tài liệu, mã mục, SHA-256 và vị trí trong văn bản gốc. Bỏ qua nếu đoạn thứ hai hoặc thứ ba đã có trong nhóm chính.
2. Chỉ xét đoạn thứ ba khi văn bản bắt đầu bằng chữ hoa. Đây là dấu hiệu gần đúng, có thể bỏ sót câu bắt đầu bằng tên biến hoặc chọn nhầm một câu phụ thuộc đoạn trước.
3. Mỗi thuật ngữ khớp nguyên cụm được tính theo số từ. Các từ `negative`, `zero`, `default` và `empty` được cộng thêm một điểm để ưu tiên giới hạn tham số và trường hợp đặc biệt. Đoạn thứ ba cần đạt ít nhất hai điểm và cao hơn đoạn thứ hai.
4. Thông thường, xét đoạn đủ điều kiện sau nhóm chính, trước các đoạn liền kề bổ sung. Với câu hỏi một phiên bản, nếu đoạn đầu chỉ có một dòng còn mở ngoặc và đoạn thứ hai chứa dấu đóng ngoặc, xét đoạn mô tả ngay sau đoạn đầu. Quy tắc này có thể đẩy một API cạnh tranh ra khỏi ngữ cảnh.
5. Chỉ đưa đoạn mô tả vào ngữ cảnh khi đã giữ được đoạn đầu và còn đủ ngân sách. Hai đoạn giữ ID riêng để tránh ghép văn bản bị ngắt quãng thành một trích dẫn.

## Tái lập

Dùng [lệnh chạy bốn bộ phát triển](BEHAVIOR.md), đổi hai giá trị của vòng lặp thành `vi_api_behavior_v1` và `vi_api_detail_v1`. Với `--profile`, trường `detail_ids` liệt kê các đoạn được đề xuất. Đối chiếu với `ranked_ids` để biết đoạn nào được giữ và `context_skips` để biết lý do loại.

Hồ sơ cục bộ nằm trong `results/runs/p1_behavior_20261215` (đối chiếu), `results/runs/p1_detail_20261215` (lần đầu) và `results/runs/p1_detail_final_20261215` (sau khi ưu tiên mô tả cho chữ ký bị cắt). Mỗi thư mục có `inputs.json` lưu SHA-256 đầu vào.
