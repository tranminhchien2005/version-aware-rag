# P1 · Dịch truy vấn Việt–Anh trên CPU

Ngày 13/12/2026. Cấu hình thử nghiệm `vi_translate_v1` dùng `Helsinki-NLP/opus-mt-vi-en` tại revision `c8d2853e77f5fae31124d993e0b35176b1c8914e`. Mô hình chạy cục bộ. Chỉ bước tải ban đầu cần mạng. Không gửi câu hỏi tới dịch vụ dịch hay Gemini.

## Cách ghép hai ngôn ngữ

1. Giữ đường truy xuất tiếng Việt của [vi_api_coverage_v1](COVERAGE.md). Chỉ dịch khi câu có dấu tiếng Việt và chưa nhận diện tên API, gợi ý API hoặc module. Trong lần thử ban đầu, mô hình hiểu nhầm “Lam sao” thành tên người nên câu không dấu vẫn dùng cách cũ.
2. Bỏ bản dịch chạm giới hạn sinh 96 token, vượt độ dài đầu vào MiniLM hoặc còn dưới hai từ khóa sau khi lọc. Cùng một bản dịch được dùng cho các phiên bản trong một lần tìm.
3. Mã hóa bản tiếng Anh bằng MiniLM. Xét tối đa 64 định nghĩa khớp từ khóa tiếng Anh, lọc theo phiên bản ở B. Chọn tối đa một ứng viên bổ sung mỗi lượt xếp hạng. Giữ nhóm kết quả chính, ưu tiên nguồn dịch trong phần ngữ cảnh bổ sung. Nguồn dịch vẫn có thể cạnh tranh với các đoạn bổ sung khác trong giới hạn token.

Lần đầu thay vị trí cuối trong nhóm chính làm mất hai lượt ở A và một lượt ở B trên bộ phát triển. Đã thay đổi cách ghép trên bộ phát triển rồi chạy lại cả hai cấu hình với bốn luồng Torch. Cố định thuật toán trong suốt lần đo đối chiếu. Các bộ test đã được xem trong các thử nghiệm trước. Một số câu được tạo tự động và chưa có người duyệt. Chỉ số đo số lượt có đủ một bộ ID bằng chứng.

## Kết quả đối chiếu với vi_api_coverage_v1

| Bộ câu | Lượt | A trước → sau | B trước → sau |
|---|---:|---:|---:|
| Bốn bộ phát triển | 82 | 66 → 66 | 77 → 77 |
| 12 họ module mới | 24 | 1 → 1 | 2 → 2 |
| 12 họ module cũ | 24 | 5 → 5 | 5 → 7 |
| 8 nhu cầu chuyển giao | 16 | 10 → 10 | 10 → 10 |
| Kiểm tra chéo cũ | 24 | 5 → 4 | 7 → 5 |
| Tổng số lượt | 170 | 87 → 86 | 101 → 101 |

Trong 170 lượt mỗi chế độ, 87 lượt dùng bản dịch. Những câu còn lại giữ nguyên thứ tự ID. B lấy thêm đủ nguồn cho `family_08_accented` và `family_12_accented` nhưng mất `vi_holdout_group_runs` và `vi_holdout_temporary_tree`. A cũng mất lượt thứ hai. Ở hai câu này bản dịch đưa các mục như `bisect.insort_left` và `msilib.FCICreate` vào ngữ cảnh, cạnh tranh với các đoạn tiếp theo của API đích.

Độ chính xác của bản dịch thuật ngữ còn hạn chế. Ví dụ, câu về trường dữ liệu được dịch thành “school name”. Trên 12 câu có dấu của nhóm module mới, trung vị thời gian truy xuất B tăng từ 106 lên 741 ms. Số đo trên CPU máy phát triển, có lúc chạy đồng thời kiểm thử nên chỉ dùng tham khảo. Không bật mặc định. Nên đánh giá độ chính xác của thuật ngữ và bảo vệ đoạn nối tiếp trước khi thử lại.

Đã đối chiếu SHA-256 đầu vào trước và sau, kiểm tra tập ID bằng chứng từng lượt, phiên bản nguồn B, ID trùng và ngân sách token. [Số liệu từng bộ](translation_metrics.json) ghi số lượt đủ nguồn ở hai cấu hình, số lượt dùng dịch, thay đổi ID, các câu tăng giảm và trung vị thời gian trên cùng nhóm có dùng dịch.

## Chạy lại trên PowerShell

Từ thư mục dự án đã có môi trường Python 3.11, MiniLM và chỉ mục P0. Cài hai thư viện phụ vào thư mục riêng. Các phụ thuộc chung đã có trong môi trường thử nghiệm.

```powershell
.venv\Scripts\python.exe -m pip install --target .cache/vi_translation --no-deps --only-binary=:all: sentencepiece==0.2.1 sacremoses==0.1.1
$env:PYTHONPATH = ".;$PWD\.cache\vi_translation"
$env:HF_HUB_OFFLINE = '0'
$env:HF_HUB_DISABLE_XET = '1'
.venv\Scripts\python.exe -m src.vi_translation
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
foreach ($v in 'vi_api_coverage_v1','vi_translate_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions data/p1_discovery/dev.jsonl --query-expansion $v --out "results/runs/recheck_dev_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Khi đã tải mô hình, chỉ cần đặt đường dẫn thư viện và chạy phần offline. Với `--profile`, báo cáo có thể chứa bản dịch câu hỏi trong `translation` và danh sách ứng viên trong `translation_leads`. Trường `translation_model` ghi tên và phiên bản mô hình. Báo cáo từng lượt và mã băm đầu vào của lần đo nằm ở `results/runs/p1_translation_20261213/` trên máy phát triển.
