# P1 · Xếp hạng định nghĩa theo số ý khớp

Ngày 13/12/2026. Bản thử `vi_api_coverage_v1` chạy trên MiniLM và chỉ mục định nghĩa hiện có, không cần E5. Đã phát triển và đo trên cùng bốn bộ dev gồm 82 lượt. Một số nhu cầu xuất hiện hai lần, có dấu và không dấu. Không dùng các kết quả này để suy rộng sang câu mới.

## Truy vết bảy lượt thiếu mục API ở B

Đã chạy lại [E5 có chọn lọc](E5.md) và kiểm tra thứ tự ID trả về trùng nhật ký cũ. Bảng ghi hạng đầu tiên khớp URL đích trong từng danh sách trước khi kết hợp. Dấu – nghĩa là không tìm thấy trong giới hạn đã xét. Nhánh có tên module ở câu JSON bỏ qua tìm định nghĩa ban đầu.

| API và cách hỏi | Định nghĩa trong 12 | Toàn văn trong 20 | Đủ ID sau thay đổi |
|---|---:|---:|---|
| os.path.getsize có dấu | 6 | 8 | Có |
| os.path.getsize không dấu | 7 | 8 | Có |
| shutil.move không dấu | 4 | 15 | Chưa |
| os.path.isabs | – | – | Chưa |
| json.loads | Bỏ qua | 8 | Chưa |
| itertools.islice | – | – | Chưa |
| fnmatch.fnmatchcase | 1 | 2 | Có |

Năm lượt có API trong ít nhất một danh sách nhưng bị loại sau đó. Hai lượt còn lại thiếu API trong cả tìm định nghĩa, toàn văn và 20 ứng viên vector. Khi mở rộng tìm định nghĩa lên 64, `os.path.isabs` xuất hiện ở hạng 15 và `itertools.islice` ở hạng 35. Cả hai vẫn bị loại khi xếp hạng.

## Thay đổi và kết quả

Giữ cách tìm ban đầu của `vi_discovery_v1`. Với câu mô tả, xét thêm tối đa 64 định nghĩa theo phạm vi phiên bản và module đã nhận diện. Ưu tiên nhiều từ khớp gần đầu đoạn, cụm từ và phần cuối tên API. Nếu ứng viên tốt nhất đã có trong nhóm chính thì giữ nguyên. Nếu thiếu, dành tối đa hai vị trí cuối cho các định nghĩa ưu tiên. Đoạn bị đẩy ra vẫn có thể được thêm khi còn ngân sách token.

Trong quá trình phát triển, việc thay vị trí cuối làm mất nguồn đã có cho `gzip.compress`, rồi tới `os.path.islink` ở lần thử tiếp theo. Bản cuối giữ cả hai nhưng chưa giải quyết được `shutil.move`. Cách chấm vẫn yêu cầu đủ một bộ ID. URL đúng chỉ dùng để chẩn đoán.

| Bộ phát triển | Số lượt | A trước → sau | B trước → sau |
|---|---:|---:|---:|
| Tìm API | 32 | 27 → 29 | 29 → 31 |
| Nhiều ý | 12 | 7 → 7 | 11 → 11 |
| Một đoạn | 24 | 19 → 20 | 22 → 22 |
| Phát triển cũ | 14 | 9 → 10 | 12 → 13 |
| Tổng | 82 | 62 → 66 | 74 → 77 |

Mốc trước là `vi_discovery_v1`, có cùng tập lượt đạt với E5 có chọn lọc trên bốn bộ này. Không mất lượt đạt ở A hay B khi so theo mã câu. Đã đối chiếu phiên bản corpus, mã băm bộ câu, ID trùng, ngân sách token và phiên bản nguồn của B. Trong năm lượt B chưa đạt, bốn lượt thiếu mục API như bảng đầu. Lượt còn lại có `re.findall` nhưng thiếu bằng chứng cho toàn bộ câu.

## Chạy lại

```powershell
$env:HF_HUB_OFFLINE = '1'
foreach ($set in 'p1_discovery/dev','p1_vi_multi_dev/questions','p1_vi_dev/questions','vietnamese_hybrid_dev_20261202/questions') {
    $name = $set.Replace('/', '_')
    foreach ($v in 'vi_discovery_v1','vi_api_coverage_v1') {
        .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions "data/$set.jsonl" --query-expansion $v --out "results/runs/${name}_$v.json"
        if ($LASTEXITCODE) { throw "Lỗi khi chạy $v trên $set" }
    }
}
```

Trường `api_candidates` trong hồ sơ cấu hình mới ghi ID nhóm chính trước khi bổ sung, danh sách tối đa 64 định nghĩa và hai ứng viên ưu tiên. Trường này có thể rỗng nếu truy vấn đi theo nhánh khác. Nhật ký cục bộ lần đo cuối nằm tại `results/runs/p1_20261213/*_lead_vi_api_coverage_v1.json`.
