# P1 · Ghép ứng viên API vào ngữ cảnh

Ngày 14/12/2026. So sánh `vi_contiguous_v1` và `vi_api_fusion_v1` trên cùng 170 lượt ở mỗi chế độ A và B. A tìm chung, B lọc phiên bản trước khi xếp hạng. Một lượt đạt nếu ngữ cảnh cuối chứa trọn ít nhất một bộ ID bằng chứng. Chỉ số này khác với [tìm đúng URL trong top 5](README.md).

## Cách ghép

- Chỉ áp dụng cho câu mô tả chưa nhận diện được tên API, gợi ý hay module cụ thể. Câu có dấu dùng thứ hạng kết hợp từ khóa, MiniLM và E5. Câu không dấu dùng nhánh từ khóa có điểm MiniLM và bỏ qua bước mã hóa câu hỏi bằng E5. Chỉ mục E5 vẫn cần có khi khởi tạo cấu hình.
- Lấy tối đa hai URL đầu. Nếu nhóm chính chưa có URL đó thì xét đoạn mở đầu của API. Giữ ba vị trí đầu trong nhóm năm đoạn, bảo vệ cặp liền kề đã có trong nhóm và đoạn thuộc URL ưu tiên. Đoạn bị đẩy ra được đưa vào danh sách bổ sung.
- Sau khi ghép, áp dụng quy tắc [ưu tiên đoạn liền kề](../p1_discovery/CONTIGUOUS.md) và ngân sách token hiện có. Thay đổi nhóm chính có thể khiến các đoạn bổ sung khác bị mất. Trường `fusion_urls` của báo cáo ghi các URL đề xuất, còn `ranked_ids` ghi nguồn thực sự được trả về.

## Kết quả trên ngữ cảnh cuối

| Bộ câu | Lượt | A trước → sau | B trước → sau |
|---|---:|---:|---:|
| Bốn bộ phát triển | 82 | 67 → 65 | 78 → 77 |
| 12 họ module mới | 24 | 1 → 3 | 2 → 4 |
| 12 họ module cũ | 24 | 5 → 5 | 5 → 6 |
| 8 nhu cầu chuyển giao | 16 | 10 → 10 | 10 → 10 |
| Kiểm tra chéo cũ | 24 | 5 → 4 | 7 → 6 |
| Tổng | 170 | 88 → 87 | 102 → 103 |

B lấy thêm đủ nguồn cho ba câu có dấu về `multiprocessing.cpu_count`, `atexit.register` và `ipaddress.ip_address`. B mất hai lượt vì các nguyên nhân khác nhau.

- `fnmatch.fnmatchcase` từng ở vị trí thứ tư. Sau khi ghép, `re.I` và `token.NAME` chiếm hai vị trí cuối nhóm chính, còn đoạn đích bị loại.
- `tempfile.TemporaryDirectory` vẫn có mặt ở ba vị trí đầu. Đoạn bổ sung bắt đầu ở ký tự 302 của đoạn cha không còn vừa ngữ cảnh. Bảo vệ cặp có sẵn trong nhóm chính chưa đủ để giữ mọi đoạn nối tiếp.

A thêm hai lượt về `ast.literal_eval` và `ipaddress.ip_address`, mất ba lượt về `fnmatch.fnmatchcase`, `os.path.splitext` và `tempfile.TemporaryDirectory`. Tổng số cặp đoạn liền nhau trong ngữ cảnh B giảm từ 233 xuống 221. Giữ cấu hình thử nghiệm ở chế độ tùy chọn.

Đã kiểm tra đầu vào bằng SHA-256, cùng phiên bản corpus và thứ tự mã câu, không trùng ID, phiên bản ở B và ngân sách token. Đã tính lại độ phủ từ ID của cả hai cấu hình. [Số liệu và các mã câu thay đổi](fusion_metrics.json)

## Chạy lại trên PowerShell

Dùng môi trường có MiniLM, corpus và [chỉ mục E5](../p1_discovery/E5.md) đã tạo. Không cần Gemini. Ví dụ sau đo bộ chuyển giao 24 lượt.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
foreach ($v in 'vi_contiguous_v1','vi_api_fusion_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split test --questions data/p1_transfer_20261213/questions.jsonl --query-expansion $v --out "results/runs/recheck_transfer_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Các báo cáo cục bộ và tệp `inputs.json` ghi mã băm đầu vào nằm trong `results/runs/p1_fusion_20261214/`. Tám bộ đã được xem trong quá trình phát triển. Bộ 24 lượt mới dùng để xây dựng quy tắc kết hợp không nằm trong 170 lượt. Chưa đánh giá chất lượng câu trả lời sinh ra.
