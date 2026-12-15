# P1 · Xếp hạng theo hành vi API

Ngày 15/12/2026. Trên 82 câu phát triển, B tìm đủ nguồn cho 80 câu, tăng hai câu so với [bản kết hợp từ điển và ViT5](CONTEXT_TRACE.md). Cả hai câu còn thiếu đã có đúng API trong ngữ cảnh.

## Kết quả

| Chế độ | Đủ nguồn trước | Đủ nguồn sau | Đổi danh sách hoặc thứ tự | Tăng | Mất | Tổng token trước | Tổng token sau |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 66 | 68 | 5 | 2 | 0 | 114.355 | 114.561 |
| B | 78 | 80 | 6 | 2 | 0 | 114.607 | 114.170 |

Một lượt đạt khi ngữ cảnh chứa trọn ít nhất một bộ ID bằng chứng chấp nhận được. Token được đếm bằng bộ mã hóa truy xuất. Đã kiểm tra cùng câu khôi phục, danh sách ứng viên API, giới hạn token và phiên bản corpus trên 164 cặp kết quả. B chỉ trả đoạn thuộc phiên bản yêu cầu. Xem [các lượt thay đổi](behavior_metrics.json).

| Câu | API | Kết quả B |
|---|---|---|
| discovery_09_ascii | os.path.islink | Đủ bằng chứng ở hạng 4. Trước đó đoạn đúng vượt ngân sách. |
| p1_vi_04 | os.path.isabs | Đủ bằng chứng ở hạng 4. Trước đó URL đích vắng khi xét ngữ cảnh. |
| p1_vi_14 | json.loads | Đã lấy đoạn đầu của chữ ký. Định nghĩa cần thiết nằm ở đoạn thứ ba. |
| vi_hybrid_dev_islice | itertools.islice | Đã lấy hai đoạn đầu. Đoạn thứ ba nêu giới hạn giá trị âm còn thiếu. |

Hai đoạn thứ ba đều chưa vào danh sách xét ngân sách. Tăng giới hạn token riêng lẻ sẽ không đưa chúng vào danh sách. Bước tiếp theo là thử lựa chọn đoạn mô tả hành vi trong cùng mục API và đo lại những lượt bị thay thế.

## Phương pháp

`vi_api_behavior_v1` kế thừa `vi_accents_hybrid_v1`. Khi xếp hạng định nghĩa, cộng 5 điểm cho mỗi điều kiện phù hợp sau.

- Câu hỏi kiểm tra điều kiện có cụm từ hoặc nhiều từ khớp và phần đầu định nghĩa nêu kết quả True hoặc False.
- Câu hỏi nhắc đến trình lặp, phần đầu định nghĩa có “iterator” và tên API kết thúc bằng từ chỉ thao tác trong câu hỏi.
- Có cụm từ khớp đồng thời có cặp decode/deserialize hoặc encode/serialize trong truy vấn và phần đầu định nghĩa.

Quy tắc dùng từ trong truy vấn và tài liệu. Các lỗi trên bộ phát triển đã được xem khi thiết kế quy tắc, nên kết quả chưa đo được khả năng áp dụng cho câu hỏi mới. Chưa thay mặc định, chạy bộ test thực nghiệm hay gọi Gemini.

## Chạy lại

Sau khi chuẩn bị [mô hình cục bộ](ACCENTS.md), chạy từ thư mục gốc. Hồ sơ đo ngày 15/12 nằm trong `results/runs/p1_behavior_20261215` cùng SHA-256 đầu vào. Hồ sơ đối chiếu nằm trong `results/runs/p1_context_trace_20261214`.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
$sets = @{
    dev = 'data/p1_discovery/dev.jsonl'
    p1_vi_multi_dev = 'data/p1_vi_multi_dev/questions.jsonl'
    p1_vi_dev = 'data/p1_vi_dev/questions.jsonl'
    vietnamese_hybrid_dev_20261202 = 'data/vietnamese_hybrid_dev_20261202/questions.jsonl'
}
foreach ($v in 'vi_accents_hybrid_v1','vi_api_behavior_v1') {
    foreach ($name in $sets.Keys) {
        .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions $sets[$name] --query-expansion $v --out "results/runs/recheck_behavior/${name}_$v.json"
        if ($LASTEXITCODE) { throw "Lỗi khi đo $name với $v" }
    }
}
```
