# P1 · Chấm trực tiếp cặp câu hỏi và đoạn tài liệu

Ngày 14/12/2026. Cấu hình `vi_cross_encoder_v1` dùng mô hình `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` tại revision `1427fd652930e4ba29e8149678df786c240d8825`. Trọng số SafeTensors được lưu trong thư mục cache Hugging Face của người dùng. Sau khi tải mô hình, truy xuất chạy trên CPU, không gửi câu hỏi ra ngoài.

## Cách đo

So sánh với [vi_passage_rerank_v1](RERANK.md) trên cùng tám bộ câu đã xem. Giữ nhóm nguồn của `vi_contiguous_v1`, ba vị trí đầu, các cặp đoạn liền kề, giới hạn token và danh sách tối đa năm API đề xuất cho mỗi lần xếp hạng. B lọc phiên bản trước khi chọn ứng viên. Nếu URL đã có trong ngữ cảnh, bỏ qua ứng viên đó.

Cross-Encoder nhận câu hỏi gốc cùng tên API và văn bản đoạn nguồn. Các đoạn có thể bị thay và các ứng viên mới được chấm trong cùng một lô. Khi còn chỗ, có thể thêm một đoạn mà không loại nguồn cũ. Khi cần thay, điểm thô của đoạn mới phải cao hơn đoạn bị thay trên 0,5. Điểm này không phải xác suất. Chi phí token được tính lại sau từng đề xuất. Giới hạn một thay đổi cho mỗi lần xếp hạng. Câu không có ứng viên mới bỏ qua bước chấm.

Mốc thủ công dùng mức chênh 0,05 trên thang điểm riêng và quy tắc giữ từ khóa. Bản Cross-Encoder thay cả điểm lẫn quy tắc này. Kết quả phản ánh hiệu quả của toàn bộ cấu hình. Cả hai cùng dùng bốn luồng Torch. Mỗi cấu hình chạy một lượt sau khi làm nóng. Thời gian đo gồm truy xuất và đóng gói ngữ cảnh, không gồm khởi tạo mô hình hay sinh câu trả lời.

## Kết quả

| Chỉ số | A thủ công | A Cross-Encoder | B thủ công | B Cross-Encoder |
|---|---:|---:|---:|---:|
| Lượt đủ ID trên 82 lượt phát triển | 67 | 66 | 77 | 77 |
| Lượt đủ ID trên 88 lượt kiểm tra chéo | 22 | 23 | 24 | 26 |
| Lượt đủ ID trên 170 lượt | 89 | 89 | 101 | 103 |
| Trung vị thời gian truy xuất (ms) | 242 | 440 | 202 | 414 |
| Phân vị 95 thời gian truy xuất (ms) | 441 | 763 | 380 | 690 |

Cross-Encoder thực sự chấm đoạn ở 131/170 lượt mỗi chế độ. Trên riêng 131 lượt đó, trung vị thời gian của B tăng từ 238 lên 462 ms. Số liệu thời gian chỉ đại diện cho lần chạy cục bộ này.

- B lấy thêm đủ nguồn cho `discovery_09_ascii`, `family_02_accented` và `transfer_06_accented`. Ở câu về liên kết tượng trưng, `os.path.islink` được giữ lại. Hai câu có dấu tìm được `codecs.lookup` và `ipaddress.ip_address`.
- B mất `discovery_07_ascii`. Mô hình thay `os.path.getsize` bằng `imghdr.what` dù câu hỏi cần kích thước tệp.
- A lấy thêm đủ nguồn cho `transfer_01_accented` nhưng mất `p1_vi_06`.

Đã đối chiếu các mã băm đầu vào, thứ tự câu, phiên bản corpus, danh sách URL đề xuất, ID trùng, phiên bản nguồn ở B và giới hạn token. Đã tính lại độ phủ từ ID, kiểm tra mức chênh điểm khi thay và xác nhận các cặp liền kề của `vi_contiguous_v1` vẫn có mặt. [Kết quả chi tiết](cross_metrics.json)

Giữ Cross-Encoder ở chế độ tùy chọn. B tăng 2/170 so với bộ tính điểm thủ công và bằng mức 103/170 của [ghép trực tiếp](FUSION.md). Chưa có bằng chứng về cải thiện chất lượng câu trả lời. Không gọi Gemini trong lần đo này.

## Chạy lại trên PowerShell

Máy cần có môi trường dự án, MiniLM và [chỉ mục E5](../p1_discovery/E5.md). Chỉ chạy ba dòng đầu khi cần tải mô hình. Ví dụ bên dưới dùng bộ phát triển 32 lượt.

```powershell
$env:HF_HUB_OFFLINE = '0'
$env:HF_HUB_DISABLE_XET = '1'
.venv\Scripts\python.exe -m src.cross_encoder
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
foreach ($v in 'vi_cross_encoder_v1','vi_passage_rerank_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions data/p1_discovery/dev.jsonl --query-expansion $v --out "results/runs/recheck_dev_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Trong hồ sơ, `cross_encoder` ghi mô hình và SHA-256. `cross_scores` ghi điểm theo ID từng lô, `reranked` ghi thao tác đã thực hiện và `ranked_ids` ghi các đoạn cuối cùng. Báo cáo gốc và tệp `inputs.json` nằm ở `results/runs/p1_cross_20261214/` trên máy thực nghiệm.
