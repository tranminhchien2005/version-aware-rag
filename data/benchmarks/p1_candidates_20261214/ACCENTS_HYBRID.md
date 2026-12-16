# P1 · Từ điển thuật ngữ kết hợp ViT5

Ngày 14/12/2026. So sánh `vi_accents_hybrid_v1` với [vi_accents_v1](ACCENTS.md) trên cùng tám bộ. Cả hai dùng MiniLM và giữ câu hỏi gốc để nhận diện API, tìm từ khóa và lọc phiên bản. Chỉ thay văn bản dùng để tạo vector câu hỏi chính. Không thay dữ liệu P0 hoặc gọi Gemini.

## Quy tắc

1. Áp dụng cùng điều kiện đầu vào như ViT5. Bỏ qua câu đã có dấu và nhiều dạng cú pháp mã. Giữ nguyên ký tự phân cách, kiểu chữ, số, tên module đã nhận diện và từ viết tắt.
2. Tra cứu từ trái sang phải, ưu tiên cụm dài nhất. Từ điển tái sử dụng các cụm tìm kiếm của dự án và bổ sung từ vựng thường gặp khi hỏi về lập trình. Không đọc đáp án hay câu có dấu trong tập đánh giá để khôi phục câu hỏi.
3. Nếu số từ chưa nhận diện không vượt 15% tổng số từ, dùng từ điển và giữ nguyên những từ chưa biết. Nếu vượt ngưỡng, gọi ViT5. Mô hình vẫn được nạp khi khởi tạo cấu hình nên cần cùng dung lượng bộ nhớ như bản ViT5.

4. Khi ViT5 trả về một câu hợp lệ đã đổi dấu, chỉ ưu tiên từ điển cho cụm chuyên môn. Giữ dự đoán theo ngữ cảnh cho các từ còn lại, chẳng hạn “phân” trong “phân loại”. Từ “to” trong “to hop” có thể đổi thành “tổ” nhưng vẫn giữ nguyên trong “file to file”.

## Kết quả

**Giữ cấu hình mặc định `vi_technical_v2`.** Bản kết hợp nhanh hơn trên nhóm đủ điều kiện nhưng bỏ sót hai lượt đủ nguồn ở B so với ViT5. [Số liệu từng bộ và ID các lượt thay đổi](hybrid_accents_metrics.json) dùng `baseline` cho ViT5 và `restored` cho bản kết hợp.

| Chỉ số | ViT5 | Từ điển kết hợp ViT5 |
|---|---:|---:|
| Khớp nguyên văn câu có dấu đối chiếu | 12/48 | 21/48 |
| A đủ ít nhất một bộ bằng chứng | 92/170 | 89/170 |
| B đủ ít nhất một bộ bằng chứng | 108/170 | 106/170 |
| B đủ bằng chứng trên câu ASCII | 37/60 | 35/60 |
| B đủ bằng chứng trên 48 câu có bản đối chiếu | 27/48 | 25/48 |
| B trung vị trên 170 lượt (ms) | 197 | 139 |
| B trung vị trên 56 lượt đủ điều kiện (ms) | 1.066 | 192 |
| B p95 trên 56 lượt đủ điều kiện (ms) | 1.623 | 1.529 |

Trong 56 lượt đủ điều kiện ở B, 29 lượt chỉ dùng từ điển có trung vị 120 ms và độ phủ giảm từ 22 xuống 20. 27 lượt còn gọi ViT5 có trung vị 1.143 ms và giữ 11 lượt đủ nguồn. Trung vị chung giảm mạnh vì nhánh nhanh chiếm hơn một nửa số lượt. Các câu chậm vẫn mất khoảng 1,5 giây ở p95. Đây là số đo một lần trên CPU.

B không tăng lượt nào và mất hai lượt sau.

- `discovery_09_ascii` khôi phục đúng “liên kết tượng trưng”. Đoạn `ch_8ac821f3ecececbc30e5` đứng thứ năm khi dùng ViT5 và không còn trong sáu đoạn trả về của bản kết hợp.
- `family_09_ascii` còn từ thiếu dấu và chọn sai “mỗi” trong cụm “thẻ mới”. Tỷ lệ từ đã tra được chưa bảo đảm đúng nghĩa.

Bản thử ban đầu đạt A 88 và B 105 trên 170 lượt. Sau khi giữ dự đoán theo ngữ cảnh và sửa quy tắc cho “to” trong cụm chuyên môn, đã chạy lại cả tám bộ. Đây là kết quả thăm dò trên dữ liệu đã xem. Cần đánh giá độc lập trước khi quyết định triển khai.

Các tệp cục bộ trong `results/runs/p1_accents_hybrid_20261214` chứa kết quả ban đầu và ViT5 đối chiếu. Thư mục `results/runs/p1_accents_final_20261214` chứa kết quả kết hợp sau điều chỉnh. Mỗi lần chạy có `inputs.json` ghi SHA-256 của mã nguồn, cấu hình, kho đoạn, vector và các bộ câu. Đã đối chiếu lại bộ ID, phiên bản ở B và giới hạn token cho từng lượt.

## Chạy lại

Máy cần có mô hình ViT5 đã tải theo [hướng dẫn](ACCENTS.md). Ví dụ sau đo bộ phát triển tìm API. Để chạy lại các bộ khác, thay đường dẫn, tên đầu ra và giá trị `--split` theo bảng.

| Bộ | Tệp trong thư mục data | split |
|---|---|---|
| dev | p1_discovery/dev.jsonl | dev |
| p1_vi_multi_dev | p1_vi_multi_dev/questions.jsonl | dev |
| p1_vi_dev | p1_vi_dev/questions.jsonl | dev |
| vietnamese_hybrid_dev_20261202 | vietnamese_hybrid_dev_20261202/questions.jsonl | dev |
| new | p1_transfer_20261213/questions.jsonl | test |
| families | p1_discovery_families/questions.jsonl | test |
| transfer | p1_discovery/test.jsonl | test |
| old | vietnamese_holdout_20261202/questions.jsonl | test |

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
foreach ($v in 'vi_accents_hybrid_v1','vi_accents_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions data/p1_discovery/dev.jsonl --query-expansion $v --out "results/runs/recheck_dev_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Với `--profile`, `accent_route` cho biết nhánh từ điển hoặc ViT5. Trường `restored_query` chỉ xuất hiện nếu văn bản đưa vào MiniLM khác câu gốc. Thời gian đo sau khi làm nóng, dùng bốn luồng Torch, gồm cả truy xuất và đóng gói ngữ cảnh. Các lượt có dấu và không dấu của cùng nhu cầu không phải các mẫu độc lập. Những bộ này đã được xem trong quá trình phát triển.
