# P1 · Đánh giá chuyển giao ngày 13/12/2026

**Giữ cấu hình mặc định.** Trên 12 nhu cầu mới, cách xếp hạng theo số ý khớp không cải thiện số lượt đủ nguồn. Ở B cả hai phương án đạt 2/24. Mức 77/82 trước đó chỉ mô tả kết quả trên bộ phát triển đã dùng để điều chỉnh thuật toán.

## Phạm vi và cách đo

[Bộ mới](questions.jsonl) được tạo tự động sau khi hoàn thành thuật toán, với API đích đã biết trước. Mỗi nhu cầu có hai cách viết, có dấu và bỏ dấu. Sáu nhu cầu dùng Python 3.10, sáu dùng 3.11. Mười hai họ module không trùng họ trong URL nguồn của bảy bộ P1 đã đo. Tên định dạng như SQLite và bzip2 vẫn có thể gợi ý công nghệ. Đây là kiểm tra chuyển giao nội bộ. Câu hỏi và ID bằng chứng chưa được người duyệt độc lập xác nhận. Nhật ký ứng dụng chưa có mẫu phù hợp để đánh giá bằng câu hỏi thực tế.

Đã ghi [SHA-256 đầu vào](inputs.json) trước khi chạy và kiểm tra lại sau khi chạy. Hai phương án dùng cùng cấu hình ngoại trừ lựa chọn mở rộng truy vấn. Không thay đổi thuật toán hoặc nhãn trong quá trình đo. Đã kiểm tra thứ tự mã câu, giới hạn token, ID trùng, phiên bản ở B và tính lại độ phủ từ các ID trả về. Không gọi Gemini.

## Số lượt có đủ ít nhất một bộ ID

So sánh `vi_discovery_v1` → `vi_api_coverage_v1`. Cả hai là cấu hình thử nghiệm. Phép đo này chưa so trực tiếp với cấu hình ứng dụng mặc định `vi_technical_v2`.

| Bộ câu | Lượt | A tìm chung | B lọc phiên bản |
|---|---:|---:|---:|
| 12 họ module mới | 24 | 1 → 1 | 2 → 2 |
| 12 họ module đã xem | 24 | 5 → 5 | 5 → 5 |
| 8 nhu cầu chuyển giao đã xem | 16 | 10 → 10 | 10 → 10 |
| Kiểm tra chéo cũ | 24 | 6 → 5 | 7 → 7 |

Ở B, hai phương án đạt đúng cùng các mã câu trên từng bộ. Trên bộ mới chỉ hai câu có dấu về `bz2.compress` và `getpass.getuser` đạt. Không có nhu cầu nào đạt ở cả hai cách viết. Ở A, bản mới mất `vi_holdout_regex_empty` trên bộ kiểm tra chéo cũ. [Số liệu và mã câu](metrics.json)

## Vì sao B thiếu nguồn trên bộ mới?

Phân loại 22 lượt chưa đạt của `vi_api_coverage_v1` theo ngữ cảnh cuối và danh sách định nghĩa bổ sung trước khi chọn hai ứng viên ưu tiên.

| Tình trạng | Lượt |
|---|---:|
| Không có danh sách định nghĩa bổ sung hoặc danh sách rỗng | 5 |
| Có danh sách nhưng thiếu API đích trong 64 ứng viên | 11 |
| Có API đích trong danh sách nhưng thiếu trong ngữ cảnh cuối | 5 |
| Có đúng mục API trong ngữ cảnh nhưng thiếu ID bằng chứng | 1 |

Danh sách bổ sung chỉ là một nhánh tìm kiếm. Các số trên chưa xác định nguồn có mặt trong mọi nhánh khác hay không. Nên đo khả năng tìm được API trong nhóm ứng viên trên tập phát triển mới trước khi tiếp tục tối ưu thứ tự. Giữ bộ này làm bộ hồi quy đã xem.

## Chạy lại bộ mới

```powershell
$env:HF_HUB_OFFLINE = '1'
foreach ($v in 'vi_discovery_v1','vi_api_coverage_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split test --questions data/benchmarks/p1_transfer_20261213/questions.jsonl --query-expansion $v --out "results/experiments/runs/recheck_new_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Ba tệp test còn lại được liệt kê trong `inputs.json`. Báo cáo gốc từng lượt nằm cục bộ ở `results/experiments/runs/p1_transfer_20261213/`.
