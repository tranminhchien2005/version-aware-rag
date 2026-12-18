# P1 · Khôi phục dấu tiếng Việt cho truy xuất

Ngày 14/12/2026. Cấu hình thử nghiệm `vi_accents_v1` kế thừa [vi_contiguous_v1](../p1_discovery/CONTIGUOUS.md). Dùng [ViT5 khôi phục dấu](https://huggingface.co/hao0256/vit5-vietnamese-diacritics) tại revision `6eb5cfe2c63fab3561c15673c6f2279d4da82e50`. Mô hình chạy trên CPU, ngoại tuyến sau khi tải. Không gọi Gemini.

## Phạm vi thay đổi

- Chỉ xét câu ASCII dài tối đa 512 ký tự có ít nhất hai từ gợi ý tiếng Việt khác nhau. Bỏ qua câu đã có dấu, tên API viết rõ và nhiều dạng cú pháp mã như dấu gạch dưới, lời gọi hàm, đường dẫn, chuỗi trong dấu nháy. Đây là quy tắc nhận diện đơn giản, có thể bỏ sót câu tiếng Việt hoặc nhận nhầm câu tiếng Anh.
- Đối chiếu từng từ sau khi bỏ dấu. Nếu số từ, thứ tự hoặc chữ cái khác bản gốc thì giữ nguyên cả câu. Giữ cách viết hoa, dấu câu, khoảng trắng, số, tên module đã nhận diện và một số thuật ngữ kỹ thuật. Nếu bản khôi phục vượt giới hạn đầu vào MiniLM thì dùng câu gốc.
- Chỉ thay đầu vào vector của câu hỏi chính. Phần nhận diện API, phân tích từ khóa, bộ lọc phiên bản và câu hỏi người dùng vẫn dùng văn bản ban đầu. Không lấy bản có dấu của bộ câu làm đầu vào khôi phục.

Kiểm tra chữ cái chưa đủ để bảo đảm nghĩa. Ví dụ, mô hình khôi phục “can bac hai” thành “cần bậc hải” trong một câu phát triển. Không nên hiển thị bản khôi phục như câu do người dùng viết.

## Kết quả đối chiếu

| Chỉ số | A gốc | A ViT5 | B gốc | B ViT5 |
|---|---:|---:|---:|---:|
| Đủ bộ ID trong 170 lượt | 88 | 92 | 102 | 108 |
| Đủ bộ ID trong 60 lượt không dấu | 28 | 32 | 31 | 37 |
| Đủ bộ ID trong 48 lượt không dấu có câu đối chiếu | 20 | 24 | 21 | 27 |
| Trung vị trên 170 lượt (ms) | 131 | 199 | 134 | 197 |
| Phân vị 95 trên 170 lượt (ms) | 236 | 1.424 | 245 | 1.418 |
| Trung vị trên 56 lượt đủ điều kiện (ms) | 119 | 1.054 | 126 | 1.075 |

Các nhóm trên lồng nhau. Có 54/60 câu không dấu thực sự thay đổi đầu vào vector. Với 48 câu không dấu có bản gốc để đối chiếu, 46 câu thay đổi và chỉ 12 câu trùng hoàn toàn bản có dấu. Đây là phép so sánh toàn câu. Khôi phục đúng từng từ và tìm đủ bằng chứng là hai tiêu chí khác nhau.

B lấy thêm đủ nguồn cho sáu câu về `shutil.move`, `webbrowser.open_new_tab`, `bz2.compress`, `getpass.getuser`, `random.getrandbits` và `time.time_ns`. Một lượt thuộc bộ phát triển, năm lượt thuộc các bộ kiểm tra chéo. Cả A và B đều không mất lượt đã đạt. Những câu không thay đổi đầu vào vector giữ nguyên thứ tự ID. Đã đối chiếu mã băm tập câu, phiên bản corpus, mã câu, ID trùng, giới hạn token, phiên bản tài liệu ở B và tính lại độ phủ từ ID. [Số liệu từng bộ và mã câu tăng giảm](accents_metrics.json)

Hai cấu hình chạy lần lượt trên cùng máy với bốn luồng Torch, mỗi cấu hình một lượt sau khi làm nóng. Thời gian gồm truy xuất và đóng gói ngữ cảnh, không gồm tải mô hình. Các bộ đã được xem trước, có câu được tạo tự động chưa qua duyệt. Kết quả chưa phản ánh chất lượng trả lời trên câu thật của người dùng. Giữ cấu hình tùy chọn vì độ trễ và sai dấu ở từ chuyên môn.

## Chạy lại

Dùng môi trường đã có MiniLM, chỉ mục tài liệu và các thư viện của dự án. Ba dòng đầu chỉ cần khi tải mô hình. Tệp trọng số khoảng 904 MB nằm trong thư mục cache Hugging Face của người dùng.

```powershell
$env:HF_HUB_OFFLINE = '0'
$env:HF_HUB_DISABLE_XET = '1'
.venv\Scripts\python.exe -m src.vi_accents
$env:HF_HUB_OFFLINE = '1'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
foreach ($v in 'vi_accents_v1','vi_contiguous_v1') {
    .venv\Scripts\python.exe -m scripts.evaluate retrieval --profile --allow-draft --split dev --questions data/p1_discovery/dev.jsonl --query-expansion $v --out "results/runs/recheck_dev_$v.json"
    if ($LASTEXITCODE) { throw "Lỗi khi chạy $v" }
}
```

Báo cáo có trường `accent_model` ghi tên, phiên bản và SHA-256. Trường `restored_query` trong hồ sơ từng lượt chỉ xuất hiện khi văn bản đưa vào MiniLM đã thay đổi. Nhật ký và mã băm đầu vào của lần đo nằm ở `results/runs/p1_accents_20261214/` trên máy phát triển.
