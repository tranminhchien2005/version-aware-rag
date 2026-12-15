# P1 · Bổ sung đoạn liền kề trong cùng mục API

Ngày 14/12/2026. Bản thử `vi_contiguous_v1` kế thừa [vi_api_coverage_v1](COVERAGE.md). Mục tiêu là tìm đủ bằng chứng khi một định nghĩa bị chia nhỏ. Cấu hình này dùng MiniLM hiện có, không cần tải thêm mô hình hay gọi Gemini.

## Cách chọn đoạn

1. Giữ thứ tự nhóm kết quả chính. Chỉ xét các mục có neo URL dạng tên API đầy đủ, ví dụ `re.findall`.
2. Tìm đoạn ngay trước và ngay sau bằng vị trí bắt đầu và kết thúc trong văn bản gốc. Hai đoạn phải liền nhau và trùng phiên bản, URL, ID nguồn, ID đoạn cha và SHA-256 nguồn. Loại ghi chú phiên bản tách riêng.
3. Ưu tiên lấp khoảng trống giữa hai đoạn đã chọn, sau đó xét mức khớp từ khóa và dấu hiệu câu bị ngắt. Chỉ thêm đoạn nếu một đoạn liền kề đã được nhận vào ngữ cảnh và tổng token sau khi tuần tự hóa vẫn trong giới hạn. Các đoạn bổ sung cũ tiếp tục được xét sau đó.

Lần thử đầu xét cả đoạn hướng dẫn chung. Trên bộ phát triển, ở B, một đoạn hướng dẫn đã chiếm chỗ phần tiếp theo của `textwrap.dedent`. Đã giới hạn bước ưu tiên vào neo API và kiểm thử riêng trường hợp này. Các bộ kiểm tra chéo đã được xem trước, chỉ dùng để theo dõi hồi quy. Không thay đổi nhãn hoặc ngân sách token.

## Kết quả trên tám bộ câu

| Chỉ số | A trước → sau | B trước → sau |
|---|---:|---:|
| Đủ ID trên 12 câu nhiều ý | 7 → 8 | 11 → 12 |
| Đủ ID trên 82 lượt phát triển, gồm 12 câu trên | 66 → 67 | 77 → 78 |
| Đủ ID trên 88 lượt kiểm tra chéo | 21 → 21 | 24 → 24 |
| Đủ ID trên toàn bộ 170 lượt | 87 → 88 | 101 → 102 |
| Tổng số cặp đoạn liền nhau trong ngữ cảnh | 178 → 208 | 196 → 233 |

Theo [đối chiếu từng bộ](contiguous_metrics.json), A tăng ở `p1_multi_04` và B tăng ở `p1_multi_12`. Ở B, đoạn sau của `re.findall` bổ sung thông tin về kết quả khớp rỗng. Không lượt nào đang đủ ID chuyển thành thiếu ID. Danh sách nguồn thay đổi ở 50 lượt A và 63 lượt B. Số token ngữ cảnh tăng trung bình 17,7 ở A và 15,6 ở B theo tokenizer MiniLM.

Đã kiểm tra mã băm tập câu, phiên bản corpus, nguồn đúng phiên bản ở B, ID không trùng, giới hạn token và tính liền kề của đoạn thêm vào. Một cặp được tính khi cả hai đoạn có mặt và nối tiếp nhau trong tài liệu gốc. Nhiều cặp hơn chưa chứng minh câu trả lời tốt hơn. B vẫn chỉ đạt 2/24 trên nhóm 12 họ module mới. Giữ chế độ thử nghiệm.

## Chạy lại

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
.venv\Scripts\python.exe -m unittest tests.test_contiguous_retrieval
foreach ($v in 'vi_api_coverage_v1','vi_contiguous_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions data/p1_vi_multi_dev/questions.jsonl --query-expansion $v --out "results/runs/recheck_multi_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Trong báo cáo, `adjacent_ids` là danh sách đề xuất trước khi áp giới hạn token. Đối chiếu với `ranked_ids` để biết đoạn thực sự có trong ngữ cảnh. Nhật ký gốc nằm trong `results/runs/p1_contiguous_20261214/` cho mốc so sánh và lần thử đầu, `results/runs/p1_contiguous_api_20261214/` cho lần thử giới hạn theo API. Mỗi thư mục có tệp `inputs.json` ghi mã băm đầu vào.
