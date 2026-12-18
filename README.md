# Hỏi đáp tài liệu Python theo phiên bản

Ứng dụng RAG trả lời câu hỏi tiếng Việt dựa trên tài liệu Python **3.10 và 3.11**. Bạn có thể xem đoạn nguồn cho từng nhận định, so sánh hai phiên bản hoặc kiểm tra khả năng tương thích của mã Python. Kho chính có 933 trang và 80.803 đoạn. Python 3.12 dùng [kho thử nghiệm riêng](data/corpus/p13_stdlib/README.md).

[Thử ứng dụng V2](https://python-version-rag-v2.streamlit.app/) · [Kết quả thực nghiệm](#ba-cấu-hình-và-kết-quả)

## Chạy trên Windows

Cài Python 3.11 rồi mở PowerShell tại thư mục chứa [app.py](app.py). Với bản ZIP gọn, chạy lệnh sau một lần khi có mạng để cài thư viện, tạo `.env` và tải mô hình tra cứu.

```powershell
.\setup.ps1 -DownloadModel
```

- **Bản ZIP gọn** có sẵn các chỉ mục. Trên máy mới, dùng `.\setup.ps1 -DownloadModel` ngay từ lần cài đầu để tải mô hình embedding. Sau đó bạn có thể tra cứu nguồn ngoại tuyến.
- **Bản ZIP ngoại tuyến** có thêm mô hình embedding trong `.cache`. Giữ thư mục này khi giải nén và dùng `.\setup.ps1`.
- **Bản clone từ GitHub** cần tải chỉ mục và mô hình khi tra cứu lần đầu. Chạy `$env:RAG_CLOUD_CORPUS = "1"` trong cùng cửa sổ PowerShell trước khi mở ứng dụng. Chế độ này chỉ lưu lịch sử trong phiên.
- **Hỏi đáp qua Gemini** cần `GEMINI_API_KEY` và `LLM_MODEL` trong `.env` trên máy hoặc trong Secrets trên Streamlit Cloud. Dùng **Tra cứu nguồn** để thử tìm kiếm khi chưa cấu hình Gemini.

```powershell
.\run_app.cmd
```

Mở địa chỉ Local URL mà Streamlit hiển thị. Những lần sau chỉ cần chạy lại ứng dụng với cấu hình dữ liệu tương ứng.

## Thử trong vài phút

Mở **Hướng dẫn sử dụng** ở thanh bên để chọn chức năng. Nút **Cách dùng** ở đầu mỗi màn hình hướng dẫn ba bước kèm ví dụ. Chọn câu mẫu để điền sẵn câu hỏi và phiên bản. Bạn có thể chỉnh lại trước khi nhấn **Tra cứu**.

1. Mở **Tra cứu nguồn**, chọn mẫu **3.10 và 3.11** rồi nhấn **Tra cứu**. Với `math.cbrt`, hãy xem liên kết tài liệu 3.11 và thông báo thiếu đoạn ở 3.10. Bước này không cần Gemini.
2. Mở **Hỏi đáp tài liệu**, chọn mẫu **Python 3.11** và giữ cấu hình B. Nhấn **Tra cứu** rồi đối chiếu kết quả `dict` của `tomllib.loads` với nguồn.
3. Chọn C để xem cách hệ thống kiểm chứng từng ý. Trong **Kiểm tra tương thích**, thử `math.sumprod([1], [2])` với Python 3.11 rồi đổi sang 3.12 để so sánh cảnh báo.

## Ba cấu hình và kết quả

| Cấu hình | Cách xử lý | P1.4 · 17/12 · Đã chấm | P1.4 · 15/12 · Đã duyệt | P0 · 13/12 |
| --- | --- | ---: | ---: | ---: |
| A | Tìm trong kho chung | 31/48 | 30/48 | 14/20 |
| B | Lọc nguồn theo phiên bản | **37/48** | 33/48 | 15/20 |
| C | Kiểm chứng từng nhận định trong bản nháp B | **37/48** | 31/48 | 14/20 |

Ở [lượt P1.4 ngày 17/12](results/experiments/p14_20261217/BAO_CAO.md), B và C cùng đúng **77,08%** trên toàn bộ đề. C giữ 37 câu đúng và chặn 2 trong 3 câu sai của B. Trong 11 câu C mất điểm, 7 câu thiếu nguồn, 2 câu bị chặn, 1 câu gặp lỗi 503 và 1 câu trả lời sai. Cả 7 câu thiếu nguồn đều mô tả tác vụ mà không nêu tên hàm cần tìm.

Lượt 17/12 có nhiều câu đúng nhất trong hai lần chạy P1.4. Trần Minh Chiến chấm cả 144 lượt ngày 17/12 và xác nhận điểm ngày 18/12/2026. Trần Minh Chiến duyệt kết quả P1.4 ngày 15/12 và P0 ngày 13/12. [Lượt đã duyệt ngày 15/12](results/experiments/p14_20261215/BAO_CAO.md) dùng cùng [48 câu](data/benchmarks/p14_48_20261215/approved/questions.jsonl). Lượt sau ít lỗi dịch vụ hơn và hai câu trong đề đã được dùng để sửa C. [P0 ngày 13/12](results/experiments/p0_20261213/metrics.md) chỉ tính 20 câu cần trả lời trong [bộ 24 câu](data/benchmarks/final24_20261212/README.md), nên không so sánh trực tiếp tỷ lệ với P1.4.

Trong **Nghiên cứu và đánh giá**, mở **Nhật ký demo** để xem một lượt hỏi đáp và nguồn trích dẫn. Mở **Kết quả thực nghiệm** để so sánh A/B/C trên P1.4 hoặc P0, hoặc chọn **Phát lại từng câu · 24/11** để xem 24 câu đã chấm.

## Đọc mã và kiểm tra

[Bộ truy xuất](src/retrieval/retrieve.py) tìm đoạn nguồn. [Pipeline](src/core/pipeline.py) điều phối việc sinh và kiểm chứng câu trả lời. [Giao diện](src/ui/) hiển thị nguồn và kết quả.

| Thư mục | Nội dung |
| --- | --- |
| [src/](src/) | Điều phối và lịch sử trong `core`, tìm nguồn trong `retrieval`, sinh câu trả lời trong `generation`, kiểm chứng trong `verification`, phân tích phiên bản trong `compatibility`, giao diện trong `ui`
| [scripts/](scripts/) | `build` dựng dữ liệu, `evaluate` chạy thực nghiệm, `audit` kiểm định, `release` chạy demo và đóng gói |
| [tests/](tests/) | Kiểm thử theo sáu nhóm mã nguồn và `integration` cho các luồng liên mô-đun |
| [data/](data/) | `sources` chứa danh mục và HTML, `corpus` chứa kho và chỉ mục, `benchmarks` chứa bộ câu hỏi và hồ sơ duyệt |
| [examples/replay/](examples/replay/) | Dữ liệu mẫu để xem nhật ký và phát lại câu trả lời trên web |
| [results/](results/) | Bảng điểm và báo cáo của ba mốc 13, 15 và 17/12/2026 |

Chạy kiểm thử phần mềm từ thư mục dự án. Hai lệnh cuối cần dữ liệu trong bản bàn giao hoặc kho đã dựng đầy đủ.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v
.\.venv\Scripts\python.exe -m scripts.release.check_demo --json
.\.venv\Scripts\python.exe -m scripts.evaluate.run_p14 --check-only
```

Kiểm tra P1.4 đối chiếu SHA-256 của [27 tệp lịch sử](data/benchmarks/p14_48_20261215/checked_splits.json).

## Kiểm tra bản bàn giao

Chạy từ thư mục dự án sau khi cài mô hình bằng `.\setup.ps1 -DownloadModel`. Thay tên ZIP nếu cần.

```powershell
.\.venv\Scripts\python.exe -m scripts.release.check_package .\RAG_V2_Gon_20261218.zip --use-local-model
```

Với ZIP gọn, công cụ sao chép mô hình cùng tên và phiên bản vào thư mục giải nén tạm. Kết quả ghi `embedding_source` là `local_copy`. Để kiểm tra ZIP có sẵn mô hình, bỏ `--use-local-model`. Kết quả khi đó phải là `bundled`. Cả hai chế độ đều chạy demo ngoại tuyến bằng phản hồi Gemini giả lập.

Các lệnh tái lập thí nghiệm tháng 11 cần tệp gốc ngoài gói bàn giao. Khi thiếu đầu vào, xem danh sách tệp trong thông báo lỗi. Có thể mở lại bản đã công bố bằng `git worktree add --detach ../rag-archive e8b4ac6` trong kho Git. Nhật ký chưa đưa vào Git và kho tài liệu thử nghiệm cần bản lưu riêng. Ba báo cáo tháng 12 và chức năng phát lại có đủ dữ liệu trong ZIP.
