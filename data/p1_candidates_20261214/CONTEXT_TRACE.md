# P1 · Đoạn đúng bị loại ở bước nào?

Ngày 14/12/2026. Trên bốn bộ phát triển gồm 82 lượt, **ba trong bốn lượt thiếu nguồn ở B kết hợp mất URL đích trước khi xét ngân sách token**. Cả ba URL đều đã xuất hiện trong danh sách tìm API. Ưu tiên kiểm tra cách chọn đoạn từ các ứng viên này.

| Cấu hình | Đủ bộ trước khi chọn ngữ cảnh | Đủ bộ sau khi chọn | Mất khi chọn | Có URL đích nhưng thiếu bộ từ đầu | Không có URL đích trước khi chọn |
|---|---:|---:|---:|---:|---:|
| A ViT5 | 70 | 68 | 2 | 3 | 9 |
| A kết hợp | 69 | 66 | 3 | 3 | 10 |
| B ViT5 | 79 | 79 | 0 | 0 | 3 |
| B kết hợp | 79 | 78 | 1 | 0 | 3 |

## B kết hợp

| Câu | API đích | Hạng URL trong danh sách tìm API | Kết quả |
|---|---|---:|---|
| p1_vi_04 | os.path.isabs | 18/64 | Không vào danh sách xét ngữ cảnh |
| p1_vi_14 | json.loads | 5/12 | Không vào danh sách xét ngữ cảnh |
| vi_hybrid_dev_islice | itertools.islice | 35/64 | Không vào danh sách xét ngữ cảnh |
| discovery_09_ascii | os.path.islink | 6/64 | Đoạn đúng đứng thứ 9 khi xét ngữ cảnh. Thêm đoạn này cần 1.692 token, vượt 192 token |

Ba câu đầu cũng thiếu nguồn khi chỉ dùng ViT5. Riêng câu về liên kết tượng trưng, ViT5 đưa đoạn đúng lên thứ 5 và giữ được đoạn này. Tăng giới hạn token không thể giải quyết ba trường hợp đầu nếu danh sách đầu vào giữ nguyên.

## Cách đọc và tái lập

Hạng URL chỉ cho biết có ứng viên cùng địa chỉ nguồn. Hạng đủ bộ là vị trí sớm nhất mà các đoạn từ đầu danh sách đến đó chứa trọn ít nhất một bộ ID hợp lệ. Danh sách trước khi chọn gồm cả đoạn liền kề và dự phòng. Số token tính theo bộ mã hóa của dự án. Đây là kết quả truy xuất trên dữ liệu đã xem, chưa đánh giá câu trả lời.

Chạy lệnh trong [hướng dẫn thử nghiệm](ACCENTS_HYBRID.md) cho bốn bộ có split `dev`, lưu hồ sơ `--profile` theo mẫu `<tên bộ>_<cấu hình>.json` trong thư mục dưới đây. Sau đó chạy từ thư mục gốc dự án.

```powershell
.venv\Scripts\python.exe -m scripts.context_trace results/runs/p1_context_trace_20261214 data/p1_candidates_20261214/context_trace.json
```

[Chi tiết từng lượt](context_trace.json) dùng `direct` cho ViT5 và `hybrid` cho bản kết hợp. Cả 328 lượt (82 × 2 cấu hình khôi phục dấu × 2 chế độ truy xuất) đều khớp lần đo trước về thứ tự ID, số token, hạng đủ bộ và câu khôi phục. Không chạy lại các bộ test hay gọi Gemini.
