# P1 · Kiểm tra chuyển giao ngày 15/12/2026

**Giữ mặc định `vi_technical_v2`.** Bản thử `vi_api_detail_v1` đạt 82/82 trên bộ phát triển đã dùng để thiết kế quy tắc, nhưng B không lấy đủ bộ bằng chứng nào trên 24 lượt mới. Mặc định cũng chỉ đạt 2/24. Hai bộ khác nhau về nội dung và độ khó.

## Phạm vi

Sau khi lưu [bản đóng băng](freeze.json), [12 nhu cầu](questions.jsonl) được tạo tự động từ tài liệu trong corpus với API đích đã biết trước. Mỗi nhu cầu có bản có dấu và bản bỏ dấu, sáu nhu cầu cho mỗi phiên bản. Không trùng 85 họ tài liệu theo tên trang trước dấu chấm đầu tiên trong URL nguồn của các bộ liệt kê ở [đầu vào](inputs.json). Cả hai hệ thống vẫn tìm kiếm trên cùng corpus có chứa các trang đích.

Đây là phép đo nội bộ trên câu mới. Không có người duyệt độc lập, chưa có mẫu người dùng thực tế. Mỗi nhu cầu chỉ có một bộ ID đề xuất nên có thể bỏ sót nguồn tương đương. Hai cách viết chung một nhu cầu không độc lập. [Phiếu đối chiếu](DUYET_NGUON.md) giữ trạng thái chờ duyệt.

## Kết quả

| Cấu hình | Đủ ID / 24 | Đúng URL / 24 | Có dấu / 12 | Không dấu / 12 | Trung vị / p95 (ms) | Tổng token ngữ cảnh |
|---|---:|---:|---:|---:|---:|---:|
| A mặc định | 2 | 2 | 2 | 0 | 46 / 98 | 24.325 |
| A bản thử | 1 | 1 | 1 | 0 | 310 / 2.326 | 33.439 |
| B mặc định | 2 | 3 | 2 | 0 | 46 / 78 | 24.268 |
| B bản thử | 0 | 1 | 0 | 0 | 314 / 2.470 | 33.008 |

Không cấu hình nào đủ nguồn ở cả hai cách viết của cùng một nhu cầu. B mất hai lượt có dấu về lấy mã nguồn trong kho ZIP và số kênh WAV. A cũng mất hai lượt này và tăng một lượt có dấu về đo thời gian. [Kết quả từng lượt](metrics.json) ghi lại ID trả về. Đo sau khi làm nóng, bốn luồng Torch trên CPU, một lần mỗi câu. Token do bộ mã hóa truy xuất tính. Không gọi Gemini hay chấm chất lượng câu trả lời.

## Vị trí mất bằng chứng ở B bản thử

- 19/24 lượt thiếu URL đích ngay trước khi xét ngân sách. Riêng danh sách tìm API có URL đích ở 7/24 lượt. Có 5 lượt không ghi nhận danh sách này. Danh sách tìm API chỉ là một trong nhiều nguồn ứng viên.
- 5/24 lượt có đủ ID trước khi chọn ngữ cảnh nhưng bị giới hạn 1.500 token loại mất đoạn cần thiết. Các bộ này chỉ đủ ở hạng 9–14. Xem [chẩn đoán từng lượt](diagnosis_B.json).

Ưu tiên đánh giá khả năng đưa API đúng vào nhóm ứng viên đầu trên dữ liệu phát triển riêng. Giữ nguyên kết quả lần đầu. Bộ này đã được xem, không dùng lại làm đánh giá độc lập cho lần chỉnh sửa sau.

## Tái lập

Thư mục cục bộ `results/experiments/runs/p1_holdout_20261215` chứa `source.zip` và hai hồ sơ JSON gốc. Git HEAD là mốc nền, bản ZIP gồm cả thay đổi chưa commit. Đã kiểm tra SHA-256 trước và sau khi chạy, đối chiếu ID, hạng đủ bộ, phiên bản ở B, URL và giới hạn token. Không sửa thuật toán hay nhãn trong khi đo.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
foreach ($v in 'vi_technical_v2','vi_api_detail_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split test --questions data/benchmarks/p1_holdout_20261215/questions.jsonl --query-expansion $v --out "results/experiments/runs/recheck_holdout_20261215/$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi đo $v" }
}
```
