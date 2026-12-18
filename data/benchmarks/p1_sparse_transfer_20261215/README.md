# P1.1 · Tìm API bằng thuật ngữ tiếng Việt và độ hiếm của từ

**Kết luận ngày 15/12/2026 · Giữ mặc định `vi_technical_v2`.** Tạm kết thúc vòng phát triển thuật toán P1.1. Chưa đủ căn cứ triển khai bản thử. [Mở bảng đối chiếu từng câu](DOI_CHIEU.html).

## Kết quả trên 24 lượt mới

| Cấu hình | A đủ ID | B đủ ID | B đúng URL | B có dấu | B không dấu | B trung vị / p95 | Token B |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mặc định · vi_technical_v2 | 1 | 3 | 4 | 3 | 0 | 64 / 125 ms | 24.915 |
| Bản trước · vi_api_detail_v1 | 5 | 5 | 6 | 2 | 3 | 256 / 2.418 ms | 32.870 |
| Bản mới · vi_api_sparse_v1 | 6 | 5 | 8 | 2 | 3 | 282 / 2.607 ms | 32.934 |

Mỗi bản đạt ít nhất một cách viết ở 3/12 nhu cầu với B. Bản mới và bản trước cùng đạt cả hai cách viết ở 2/12 nhu cầu, mặc định đạt 0/12. So với mặc định, B mới tăng bốn lượt về tệp ánh xạ bộ nhớ, TOML và múi giờ, mất hai lượt có dấu về DBM và biến ngữ cảnh. B không cải thiện độ phủ ID so với bản trước dù tìm đúng URL thêm hai lần. A tăng một lượt có dấu về DBM so với bản trước.

Trong [19 lượt B mới chưa đủ nguồn](diagnosis_B.json), 14 lượt vắng URL đích trước khi chọn ngữ cảnh, một lượt có URL nhưng thiếu đoạn và bốn lượt mất bằng chứng do giới hạn token. Nhánh tìm theo độ hiếm có URL đúng trong năm vị trí đầu ở 8/24 lượt. [Số liệu từng câu](comparison.json) và [mã kiểm tra đầu ra](outputs.json) lưu riêng. Không gọi Gemini, không điều chỉnh quy tắc sau khi xem kết quả mới.

**Giới hạn.** Đây là đo truy xuất nội bộ, chưa đo mức chính xác câu trả lời. Các thuật ngữ đã được mở rộng sau khi xem những bộ cũ. Chỉ dùng bộ mới này để báo cáo lần đo trên bản đã đóng băng. Ưu tiên thu câu hỏi thực tế và duyệt nguồn thay thế trước khi mở vòng cải tiến tiếp theo.

## Cách đo

Ngày 15/12/2026. Một lượt đạt khi các đoạn đã chọn chứa trọn ít nhất một bộ ID bằng chứng. A tìm trong kho chung, B lọc theo phiên bản. Mỗi lượt thử mới dùng một phiên bản và tối đa 1.500 token ngữ cảnh. Thời gian đo sau khi làm nóng trên CPU với bốn luồng Torch. Mỗi cấu hình chạy một lần cho mỗi câu nên thời gian có thể thay đổi theo tải máy.

### Thay đổi trong bản thử

[`vi_api_sparse_v1`](../../../src/retrieval/sparse_api.py) kế thừa [bản lấy thêm mô tả API](../p1_candidates_20261214/DETAIL.md). Khi câu hỏi mô tả không chỉ đích danh API hoặc module, bản thử tìm thuật ngữ tiếng Việt, giữ cách viết có dấu nếu có và so khớp với tên API, mô đun và phần đầu định nghĩa tiếng Anh. Từ xuất hiện trong ít định nghĩa được ưu tiên hơn. Điểm còn xét vị trí trong tên, cụm từ khớp và độ tương đồng vector. Cần ít nhất hai từ khớp và 12 điểm để đề xuất ứng viên.

Với câu hỏi một phiên bản, giữ ba vị trí đầu và chỉ thêm ứng viên đứng đầu nếu nó chưa có trong nhóm chính. Đoạn bị đẩy xuống vẫn được xét nếu còn ngân sách. Câu so sánh phiên bản giữ cách xử lý cũ. Câu không dấu vẫn có thể bị hiểu sai, chẳng hạn “mạng” và “mảng” đều thành “mang”.

### Kết quả phát triển

| Bộ | A trước | A mới | B trước | B mới |
|---|---:|---:|---:|---:|
| Bốn bộ ban đầu, 82 lượt | 68 | 68 | 82 | 82 |
| Tìm ứng viên, 24 lượt | 4 | 6 | 6 | 9 |
| Tổng, 106 lượt | 72 | 74 | 88 | 91 |

Lần thử đầu thay đến hai vị trí và làm mất một lượt B trên nhóm 82. Sau khi sửa cách nhận diện từ có dấu và giới hạn thay thế, bản cuối không mất lượt nào so với `vi_api_detail_v1`. Ba lượt B tăng ở hai nhu cầu về chạy mã từ đường dẫn và tìm thư mục cài gói. [Số liệu từng bộ](dev.json) gồm các ID tăng, giảm. Trung vị thời gian B trên 106 lượt tăng từ 151 lên 167 ms, p95 từ 1.476 lên 1.779 ms. Các lần đo phát triển diễn ra ở thời điểm khác nhau.

### Dữ liệu đối chiếu mới

Đã [đóng băng mã và cấu hình](freeze.json) trước khi tạo tự động [12 nhu cầu](questions.jsonl) theo các API trong kho. Mỗi nhu cầu có bản có dấu và bản không dấu. Sáu nhu cầu dùng 3.10 và sáu dùng 3.11. Họ tài liệu được xác định bằng phần tên trang trước dấu chấm đầu tiên, không trùng [97 họ đã kiểm tra](inputs.json). Bộ mới tách khỏi dữ liệu phát triển nhưng API đích đã được xác định trước khi tạo câu hỏi. [Phiếu nguồn](DUYET_NGUON.md) chưa được người duyệt độc lập xác nhận. Mỗi câu chỉ có một bộ ID đề xuất, có thể bỏ sót bằng chứng tương đương.

### Chạy lại

Từ thư mục gốc với các mô hình đã lưu cục bộ, dùng thư mục đầu ra mới để giữ nguyên hồ sơ gốc trong `results/experiments/runs/p1_sparse_transfer_20261215`. Bản ZIP trong thư mục gốc của lần đo lưu cả thay đổi chưa commit. Không cần khóa Gemini.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
$q = 'data/benchmarks/p1_sparse_transfer_20261215/questions.jsonl'
$out = 'results/experiments/runs/recheck_sparse'
$profiles = @()
foreach ($v in 'vi_technical_v2','vi_api_detail_v1','vi_api_sparse_v1') {
    $profiles += "$out/$v.json"
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split test --questions $q --query-expansion $v --out "$out/$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi đo $v" }
}
.venv\Scripts\python.exe -m scripts.evaluate.compare_retrieval $q @profiles --out "$out/comparison.json"
```
