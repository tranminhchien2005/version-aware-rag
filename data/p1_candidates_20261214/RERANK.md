# P1 · Xếp hạng lại từng đoạn trước khi thay nguồn

Ngày 14/12/2026. Cấu hình tùy chọn `vi_passage_rerank_v1` dùng quy tắc tính điểm từ tín hiệu có sẵn của MiniLM, từ khóa và thứ hạng API. Không huấn luyện thêm mô hình. E5 chạy cục bộ ở bước đề xuất API cho câu có dấu đủ điều kiện.

## Cách quyết định

1. Tạo ngữ cảnh theo [vi_contiguous_v1](../p1_discovery/CONTIGUOUS.md) trước. Lấy tối đa năm API từ [danh sách kết hợp](README.md) cho mỗi lượt xếp hạng. B lọc theo phiên bản trước khi tìm ứng viên.
2. Xét đoạn đầu của các URL chưa có trong ngữ cảnh. Điểm bằng độ tương đồng đang dùng cộng 0,5 lần tỷ lệ từ khóa khớp trong thân đoạn. Nếu URL có trong năm đề xuất, cộng thêm 0,25 chia cho thứ hạng. Cùng công thức áp dụng cho nguồn cũ và ứng viên mới.
3. Thêm tối đa một đoạn mỗi lượt xếp hạng nếu còn đủ token. Khi cần thay, giữ ba đoạn đầu, các cặp liền kề và ghi chú lịch sử. Chỉ thay đoạn có điểm thấp hơn ứng viên trên 0,05. Nếu đoạn cũ khớp từ hai từ khóa trở lên, đoạn mới phải khớp toàn bộ các từ đó. Tính lại số token của ngữ cảnh sau khi tuần tự hóa trước khi chấp nhận.

Lần đầu chỉ yêu cầu điểm mới cao hơn. B mất ba lượt phát triển so với cấu hình giữ đoạn liền kề. Đã thêm mức chênh tối thiểu và điều kiện giữ từ khóa dựa trên các lỗi phát triển rồi chạy lại đủ tám bộ. Các bộ đã được xem trước, kết quả phục vụ thử nghiệm nội bộ. Không gọi Gemini.

## Kết quả trên 170 lượt

| Cấu hình | A đủ ID | B đủ ID | Cặp đoạn liền kề ở B |
|---|---:|---:|---:|
| vi_contiguous_v1 | 88 | 102 | 233 |
| vi_api_fusion_v1 | 87 | 103 | 221 |
| vi_passage_rerank_v1 | 89 | 101 | 233 |

So với ghép trực tiếp, B khôi phục `vi_holdout_temporary_tree` và `vi_hybrid_dev_fncase`, nhưng mất bốn lượt về liên kết tượng trưng, số CPU, đăng ký hàm khi thoát và phân loại địa chỉ IP. B đạt 77/82 ở nhóm phát triển và 24/88 ở nhóm kiểm tra chéo.

So với giữ đoạn liền kề, A thêm `vi_holdout_regex_empty`. B đổi danh sách ID ở 59 lượt và mất `discovery_09_ascii`. Đoạn `os.readlink` khớp các từ về đường dẫn và liên kết nhưng mô tả thao tác đọc đích. Câu hỏi cần kiểm tra đường dẫn có phải liên kết hay không bằng `os.path.islink`. Điểm từ khóa chưa phân biệt tốt hai thao tác này. Giữ chế độ thử nghiệm.

Đã kiểm tra cùng phiên bản corpus, mã băm tập câu, giới hạn token, ID không trùng và phiên bản ở B. Đã tính lại độ phủ từ ID và kiểm tra từng cặp liền kề của `vi_contiguous_v1` vẫn có mặt ở bản mới. [Số liệu từng bộ và mã câu tăng giảm](rerank_metrics.json)

## Chạy lại

Trên máy có sẵn MiniLM, corpus và [chỉ mục E5](../p1_discovery/E5.md), chạy từ thư mục dự án. Ví dụ cho bộ phát triển 32 lượt.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
foreach ($v in 'vi_contiguous_v1','vi_api_fusion_v1','vi_passage_rerank_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions data/p1_discovery/dev.jsonl --query-expansion $v --out "results/runs/recheck_dev_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Trong báo cáo, `fusion_urls` ghi đề xuất, `reranked` ghi ID thêm và bỏ, điểm và số token sau từng thay đổi. Đối chiếu với `ranked_ids` để biết toàn bộ nguồn cuối cùng. Các thư mục cục bộ trong `results/runs/` gồm `p1_fusion_20261214` cho hai mốc so sánh, `p1_rerank_20261214` cho lần đầu và `p1_rerank_guard_20261214` cho lần cuối.
