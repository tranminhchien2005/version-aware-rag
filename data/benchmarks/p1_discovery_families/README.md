# P1 · Tìm API trên 12 họ module mới

Ngày 13/12/2026. [24 cách hỏi](questions.jsonl) gồm 12 nhu cầu, mỗi nhu cầu có một bản có dấu và một bản bỏ dấu. Sáu nhu cầu dùng Python 3.10, sáu dùng 3.11. Các câu hỏi được tạo tự động từ corpus sau khi xây dựng cấu hình thử nghiệm. Câu và nguồn đang chờ người duyệt. Hai cách viết cùng nhu cầu có chung nguồn nên chỉ có 12 nhóm độc lập về nội dung.

Mỗi nhóm dùng một họ module riêng, xác định theo phần đầu tên trang trước dấu chấm. Đã kiểm tra không trùng các URL nguồn của [sáu bộ đo trước](../p1_discovery/README.md) và bộ 24 câu P0. Các module này vẫn có trong chỉ mục truy xuất. Sau lần đo này, giữ riêng đề đánh giá cuối và tránh dùng 12 nhóm đã xem để xây quy tắc.

## Kết quả truy xuất offline

Một lượt đạt khi ngữ cảnh chứa đủ ít nhất một bộ ID bằng chứng. Cột đúng mục chỉ cần một đoạn khớp URL gồm phiên bản và neo API.

| Cấu hình | Chế độ | Đúng mục | Đủ ID | Có dấu | Không dấu | Đạt cả hai cách viết |
|---|---|---:|---:|---:|---:|---:|
| vi_hybrid_facts_v1 | A | 2/24 | 2/24 | 2/12 | 0/12 | 0/12 |
| vi_discovery_v1 | A | 7/24 | 5/24 | 3/12 | 2/12 | 2/12 |
| vi_hybrid_facts_v1 | B | 7/24 | 7/24 | 4/12 | 3/12 | 3/12 |
| vi_discovery_v1 | B | 7/24 | 5/24 | 3/12 | 2/12 | 2/12 |

B lọc theo phiên bản. P95 truy xuất của B tăng từ 84 lên 94 ms, số token ngữ cảnh trung bình tăng từ 1.295 lên 1.387 trong lần chạy này. Đây là một lượt đo trên máy phát triển. Không gọi Gemini.

### Vì sao B mất hai lượt dù số lượt đúng mục giữ nguyên?

- Nhóm 06 mất cả hai cách viết. Ngữ cảnh mới có `os.cpu_count`, trả `None` khi không xác định được số CPU. Câu yêu cầu hàm báo lỗi trong tình huống đó. Đoạn về `multiprocessing.cpu_count` nêu `NotImplementedError` đã bị loại khỏi ngữ cảnh.
- Nhóm 11 tìm đúng `bisect.bisect_left` ở cả hai cách viết. Đoạn thứ hai dừng giữa câu ở “before (to the left of)”. Đoạn thứ ba chứa “any existing entries” bị thiếu. Hai đoạn đầu gợi được đáp án nhưng chưa chứng minh trọn ý theo nhãn hiện tại.
- Bản mới lấy đủ nguồn cho cả hai cách viết ở nhóm 03 và 10, cùng bản có dấu của nhóm 09. B không có lượt đủ nguồn mới so với bản trước.

### Rà soát các mục đúng API nhưng thiếu bằng chứng ở B trên bộ cũ

Đọc lại các đoạn cùng URL của hai cấu hình. Giữ nguyên nhãn và điểm. Chưa tìm thấy bộ thay thế chứng minh trọn câu trong các đoạn đã rà.

| Mục | Phần còn thiếu |
|---|---|
| `p1_multi_12` | Ghi chú thay đổi của `re.findall` chưa nêu đầy đủ kiểu kết quả và việc tính khớp rỗng. |
| `vi_holdout_split_empty_fields` | Có quy tắc gộp khoảng trắng nhưng thiếu đầu vào minh họa hai dấu phẩy liền nhau. |
| `vi_holdout_url_five_fields` | Có số lượng thành phần nhưng thiếu tên năm trường. |
| `vi_holdout_sample_counts` | Có chữ ký và mô tả bốc không hoàn lại nhưng thiếu cách dùng số bản sao. |
| `vi_holdout_casefold` | Bản trước có ví dụ ß nhưng thiếu kết quả khi hạ chữ thường. Bản mới mất mục này. |
| `vi_holdout_csv_ragged` | Bản trước có cách điền ô thiếu nhưng thiếu cách gom ô thừa. Bản mới mất mục này. |

Vì vậy trên 24 câu kiểm tra chéo cũ, B giữ 7/24 lượt đủ ID trong khi số lượt đúng mục giảm từ 12 xuống 10. Giữ cấu hình thử nghiệm ở chế độ tùy chọn.

## Chạy lại từ thư mục dự án

```powershell
$env:HF_HUB_OFFLINE = '1'
.venv\Scripts\python.exe -m unittest tests.test_discovery_sets
foreach ($v in 'vi_hybrid_facts_v1','vi_discovery_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --split test --questions data/benchmarks/p1_discovery_families/questions.jsonl --allow-draft --query-expansion $v --out "results/experiments/runs/families_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```
