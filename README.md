# Hệ thống hỏi đáp tài liệu kỹ thuật có nhận biết phiên bản và kiểm chứng nguồn

Đồ án RAG hỏi đáp bằng tiếng Việt trên tài liệu Python 3.10 và 3.11. Dự án có ba cấu hình: A tìm trong kho chung, B lọc nguồn theo phiên bản, C kiểm chứng từng nhận định trong đúng bản nháp của B. Tên API và nội dung mã giữ nguyên. Không huấn luyện hay fine-tuning LLM.

## Bắt đầu ở đâu trong repo

| Bạn muốn xem | Mở ở đây |
| --- | --- |
| Chạy ứng dụng trên Windows | [Hướng dẫn cài đặt](#1-cài-môi-trường-trên-windows) và [run_app.cmd](run_app.cmd) |
| Giao diện và các trang demo | [app.py](app.py) và [pages/](pages/) |
| Cách tìm nguồn và trả lời | [retrieve.py](src/retrieval/retrieve.py) tìm đoạn tài liệu. [pipeline.py](src/core/pipeline.py) điều phối A/B/C. |
| Kiểm thử | [tests/](tests/) và [check_demo.py](scripts/release/check_demo.py) |
| P0, bộ đề 24 câu | [Hồ sơ bộ đề P0](data/benchmarks/final24_20261212/README.md) |
| P1.4, bộ đề 48 câu | [Câu hỏi đã duyệt](data/benchmarks/p14_48_20261215/approved/questions.jsonl) và [phiếu duyệt nguồn](data/benchmarks/p14_48_20261215/DUYET_NGUON.md) |
| Python 3.12 | [Kho rút gọn 6 mô đun](data/corpus/p13_312/README.md) và [kho thư viện chuẩn](data/corpus/p13_stdlib/README.md) |

Tên như `final24_20261212` ghi số câu và ngày tạo bộ đề. Chữ số trong `p13` và `p14` chỉ các mốc P1.3 và P1.4. Thư mục `data/` có bộ đề và danh mục nguồn. Thư mục `results/` chứa báo cáo và dữ liệu phát lại. Dùng ZIP bàn giao hoặc làm theo hướng dẫn cài đặt để có chỉ mục và mô hình tìm kiếm.

## Cấu trúc và cách kiểm tra

Mở [app.py](app.py) để theo dõi một lượt hỏi đáp. [Runtime](src/core/runtime.py) nạp chỉ mục, [pipeline](src/core/pipeline.py) gọi bộ truy xuất, sinh câu trả lời và kiểm chứng.

| Thư mục | Nội dung |
| --- | --- |
| [src/](src/) | Điều phối và lịch sử trong `core`, tìm nguồn trong `retrieval`, sinh câu trả lời trong `generation`, kiểm chứng trong `verification`, phân tích phiên bản trong `compatibility`, giao diện trong `ui` |
| [scripts/](scripts/) | `build` dựng dữ liệu, `evaluate` chạy thực nghiệm, `audit` kiểm định, `release` chạy demo và đóng gói |
| [tests/](tests/) | Kiểm thử theo sáu nhóm mã nguồn và `integration` cho các luồng liên mô-đun |
| [data/](data/) | `sources` chứa danh mục và HTML, `corpus` chứa kho và chỉ mục, `benchmarks` chứa bộ câu hỏi và hồ sơ duyệt |
| [results/](results/) | `experiments` chứa kết quả, `audits` chứa biên bản kiểm định |
| [docs/](docs/) | [Trạng thái dự án](docs/PROJECT_STATUS.md) và [lộ trình P1](docs/LO_TRINH_P1.md) |

Xem [kết quả P0 ngày 13/12](results/experiments/p0_20261213/metrics.md) và [kết quả P1.4 ngày 15/12](results/experiments/p14_20261215/BAO_CAO.md). Hai báo cáo dùng bộ câu hỏi khác nhau. Trang Streamlit phát lại thí nghiệm ngày 24/11.

Các biên bản cũ giữ nguyên đường dẫn tại thời điểm đo. Khi đọc lại, [hàm chuyển đường dẫn](scripts/audit/paths.py) định vị tệp trong cấu trúc mới. [Danh sách 27 tệp P1.4](data/benchmarks/p14_48_20261215/checked_splits.json) ghi SHA-256 của từng đầu vào. Chạy các lệnh sau từ thư mục dự án sau khi kích hoạt môi trường Python.

```powershell
python -m unittest discover -s tests -t . -v
python -m unittest tests.integration.test_p14
python -m scripts.evaluate --help
python -m scripts.release.check_demo --json
```

Lịch sử hỏi đáp cục bộ nằm trong `.local/application.jsonl`. Git và ZIP bàn giao loại trừ thư mục này. Nếu nâng cấp từ bản cũ, hãy chuyển nhật ký từ `results/runs/application.jsonl` khi ứng dụng đã đóng. Các lượt chạy thô và snapshot cục bộ trong `results/experiments/runs` và `results/experiments/frozen` cũng nằm ngoài gói.

### Kiểm tra bộ P1.4 ngoại tuyến

Chạy `python -m scripts.evaluate.run_p14 --check-only` từ gói bàn giao có kho thư viện chuẩn Python 3.10–3.12. Lệnh này đối chiếu SHA-256 đã đóng băng, dựng lại nội dung từ bản nháp và phiếu duyệt, kiểm tra các đoạn nguồn và 27 tệp lịch sử. Lệnh không gọi Gemini và không ghi kết quả. Bản clone từ Git cần dựng kho trước theo [hướng dẫn P1.3](data/corpus/p13_stdlib/README.md).

Khi chạy thực nghiệm từ ZIP, `base_commit` là `null`. Snapshot vẫn lưu mã băm mã nguồn, dữ liệu và cấu hình. Một số lượt lịch sử yêu cầu đúng phiên bản mã đã đóng băng. Khi SHA-256 khác, hãy mở snapshot của lượt đó và giữ nguyên các mã băm gốc.

Khi đóng gói từ Git, danh sách tài liệu và kết quả lấy từ Git. Khi đóng gói lại từ ZIP, chương trình dùng [danh sách bàn giao](scripts/release/published_files.txt). Tệp cục bộ ngoài danh sách trong `docs/` và `results/` sẽ bị loại. Cập nhật danh sách này khi bổ sung báo cáo công khai.

### Dịch truy vấn tùy chọn

Chế độ `vi_translate_v1` dành cho thí nghiệm truy xuất. Sau khi cài môi trường, kích hoạt môi trường ảo và chạy hai lệnh sau. Lệnh thứ hai tải mô hình dịch vào bộ nhớ đệm trên máy, cần kết nối mạng ở lần đầu.

```powershell
python -m pip install -r requirements.translation.txt
python -m src.retrieval.vi_translation
```

## Thử Python 3.12 trong luồng chính

Trên máy cục bộ, vào **Tra cứu nguồn** hoặc **Hỏi đáp tài liệu** rồi bật **Thử kho Python 3.10 – 3.12**. Chọn một phiên bản hoặc một cặp để đối chiếu. [Kho thư viện chuẩn](data/corpus/p13_stdlib/README.md) có 950 trang và 91.280 đoạn. Thử tìm `random.binomialvariate` ở 3.12 hoặc so sánh `pathlib.Path.glob` giữa 3.11 và 3.12.

Bật **Dùng kho rút gọn 6 mô đun** để quay lại [bản thử 17 trang](data/corpus/p13_312/README.md). Nếu máy chỉ có bản rút gọn, giao diện hiển thị tên sáu mô đun ngay khi bật thử. Tắt **Thử kho Python 3.10 – 3.12** để dùng kho gốc 3.10 và 3.11.

## Chọn cách tìm tài liệu Python 3.10 và 3.11

Trong **Hỏi đáp tài liệu** hoặc **Tra cứu nguồn**, chọn **Tìm kiếm** rồi nhấn **Tra cứu**. Lựa chọn này độc lập với cách trả lời A, B hoặc C.

- **Tiêu chuẩn** dùng cấu hình mặc định của dự án (`vi_technical_v2`).
- **Nâng cao (thử nghiệm)** dùng `vi_api_sparse_v1` để tìm API qua mô tả tiếng Việt, kể cả câu không dấu. Chế độ này có thể chậm hơn và bỏ sót bằng chứng. Xem [kết quả trên câu mới](data/benchmarks/p1_sparse_transfer_20261215/README.md).

Để thử mà không gọi Gemini, vào **Tra cứu nguồn**, chọn Python 3.10 và nhập `Ham nao kiem tra mot duong dan co phai lien ket tuong trung khong?`. So sánh các đoạn nguồn của hai chế độ. Khi nhập chính xác tên API, ứng dụng ưu tiên tra cứu trực tiếp. Trong lịch sử hỏi đáp, nút **Đưa câu hỏi vào biểu mẫu** khôi phục chế độ đã dùng nếu máy có đủ mô hình.

Nếu chưa có ViT5, ứng dụng vẫn chạy Tiêu chuẩn. Để tải mô hình trên máy cục bộ, chạy `.venv\Scripts\python.exe -m src.retrieval.vi_accents` từ thư mục dự án có kết nối mạng rồi tải lại trang. Lần tra cứu đầu tiên có thể mất thêm thời gian nạp mô hình. Thao tác đổi chế độ không sửa `config.json`.

## Đối chiếu từng ý

Trong **Hỏi đáp tài liệu** và **Lịch sử hỏi đáp**, mở từng ý để kiểm tra phiên bản, đoạn gốc và liên kết nguồn. Chọn **C — Lọc và kiểm chứng** để xem lý do C chấp nhận hoặc từ chối. [Phạm vi quy tắc và 24 ca thử ngoại tuyến](data/benchmarks/p12_claims_20261215/README.md).

## [P1 · Lộ trình mở rộng](docs/LO_TRINH_P1.md)

P1 tập trung tìm API bằng mô tả tiếng Việt. Xem [tìm API khi chưa biết module](data/benchmarks/p1_discovery/README.md), [xếp hạng theo từng ý](data/benchmarks/p1_vi_multi_dev/README.md) và [bản thử vi_hybrid_v2](data/benchmarks/p1_vi_dev/README.md). Mặc định vẫn là `vi_technical_v2`.

Đã [thử E5 đa ngôn ngữ trên bảy bộ câu](data/benchmarks/p1_discovery/E5.md). [Xếp hạng lại định nghĩa API](data/benchmarks/p1_discovery/COVERAGE.md) đạt 77/82 lượt đủ nguồn ở B trên bốn bộ phát triển, nhưng chỉ đạt [2/24 trên bộ chuyển giao mới](data/benchmarks/p1_transfer_20261213/README.md).

[Bản thử dịch Việt–Anh cục bộ](data/benchmarks/p1_discovery/TRANSLATION.md) giữ B ở 101/170 trên tám bộ câu, chưa được bật mặc định.

[Ưu tiên đoạn liền kề cùng API](data/benchmarks/p1_discovery/CONTIGUOUS.md) tăng B từ 101 lên 102/170 và đạt 12/12 câu phát triển nhiều ý. Chế độ này vẫn là tùy chọn.

[Đo khả năng tìm API trước khi chọn đoạn](data/benchmarks/p1_candidates_20261214/README.md) cho thấy kết hợp có chọn lọc tăng số lượt tìm đúng API trong top 5 từ 22 lên 29/64 trên ba bộ kiểm tra chéo.

[Ghép ứng viên vào ngữ cảnh](data/benchmarks/p1_candidates_20261214/FUSION.md) tăng B từ 102 lên 103/170 lượt đủ bằng chứng, còn A giảm từ 88 xuống 87/170. Giữ nguyên cấu hình mặc định.

[Xếp hạng lại từng đoạn](data/benchmarks/p1_candidates_20261214/RERANK.md) giữ đủ 233 cặp đoạn liền kề ở B nhưng chỉ đạt 101/170 lượt đủ bằng chứng. Chưa bật mặc định.

[Cross-Encoder đa ngôn ngữ](data/benchmarks/p1_candidates_20261214/CROSS_ENCODER.md) đạt 103/170 lượt đủ nguồn ở B, bằng ghép trực tiếp. Trung vị thời gian truy xuất B tăng từ 202 lên 414 ms so với bộ tính điểm thủ công.

[Khôi phục dấu bằng ViT5](data/benchmarks/p1_candidates_20261214/ACCENTS.md) tăng B từ 102 lên 108/170 so với cấu hình ưu tiên đoạn liền kề. Trên 56 câu đủ điều kiện, trung vị thời gian B tăng từ 126 lên 1.075 ms. Tính năng chưa bật mặc định.

[Kết hợp từ điển với ViT5](data/benchmarks/p1_candidates_20261214/ACCENTS_HYBRID.md) giảm trung vị thời gian B từ 1.066 xuống 192 ms trên 56 câu đủ điều kiện. Độ phủ B giảm từ 108 xuống 106/170 so với ViT5. Giữ nguyên mặc định.

[Phân tích 82 câu phát triển](data/benchmarks/p1_candidates_20261214/CONTEXT_TRACE.md) cho thấy ở B kết hợp, ba lượt mất URL đích trước khi xét giới hạn token và một lượt vượt giới hạn.

[Xếp hạng theo hành vi API](data/benchmarks/p1_candidates_20261214/BEHAVIOR.md) tăng B từ 78 lên 80/82 câu phát triển. Hai câu còn lại đã tìm đúng API nhưng thiếu đoạn thứ ba trong cùng mục tài liệu.

[Lấy mô tả ở đoạn thứ ba của mục API](data/benchmarks/p1_candidates_20261214/DETAIL.md) tăng B từ 80 lên 82/82 lượt đủ nguồn trên bộ phát triển, A giữ 68/82. Bản thử chưa được đánh giá độc lập và chưa bật mặc định.

[Kiểm tra chuyển giao trên 12 nhu cầu mới](data/benchmarks/p1_holdout_20261215/README.md) cho thấy B bản thử đạt 0/24 lượt đủ nguồn, mặc định đạt 2/24. Câu hỏi do AI soạn, chưa được duyệt độc lập. Giữ nguyên mặc định.

[Kết luận P1.1 ngày 15/12](data/benchmarks/p1_sparse_transfer_20261215/README.md) giữ mặc định. Bản thử ưu tiên thuật ngữ hiếm đạt 91/106 lượt B trên bộ phát triển và 5/24 trên bộ mới, ngang bản trước ở bộ mới. [Xem đối chiếu từng câu](data/benchmarks/p1_sparse_transfer_20261215/DOI_CHIEU.html).

## Nghiệm thu ngày 12/12/2026

Bản ứng dụng `7b46464` dùng 933 trang tài liệu và 80.803 đoạn. Trên Windows, 682 ca kiểm thử chính và 3 ca tích hợp với đủ ba trình thông dịch đều đạt. Gói P0 đã qua 7/7 luồng demo với kho thật và phản hồi Gemini giả lập. [Biên bản kiểm tra gói](data/benchmarks/final24_20261212/package_acceptance.json)

[Bộ 24 câu P0](data/benchmarks/final24_20261212/README.md) đã chạy đủ 72 lượt ngày 13/12. Xem [kết quả và cách chấm](docs/PROJECT_STATUS.md). Trang kết quả Streamlit phát lại lượt 24/11. Các kết quả bên dưới ghi theo ngày thực hiện.

## Các mốc đã xác minh trước đó

Ngày **01/12/2026**, bản checkout sạch đạt **421/421 kiểm thử phần mềm** và mở được cả hai trang Streamlit phát lại dữ liệu đã lưu. [Trạng thái dự án](docs/PROJECT_STATUS.md)

Lượt **đánh giá đã duyệt ngày 24/11/2026** có 20 câu đủ đáp án chuẩn. A trả lời đúng **6/20**, B **7/20** và C **6/20**. [Bảng điểm](results/experiments/test24_metrics_final.md) · [Nhật ký và phiếu chấm](results/experiments/test24_gemini_scored_20261124.zip)

## Mở demo bảo vệ

Bản Streamlit Community Cloud tải chỉ mục 933 trang từ GitHub Releases khi có lượt tra cứu đầu tiên. Ứng dụng kiểm tra SHA-256 trong `cloud_corpus.json`, lưu chỉ mục vào cache và tải đúng phiên bản mô hình embedding ghi trong `config.json`. Chủ app điền `GEMINI_API_KEY` và `LLM_MODEL` ở cấp gốc trong **Settings → Secrets** để bật sinh câu trả lời. Chế độ **Tra cứu nguồn** chỉ cần chỉ mục và mô hình embedding. Đặt `RAG_CLOUD_CORPUS="1"` để bật cách tải này trên đường dẫn triển khai tùy chọn. Lịch sử hỏi đáp trên bản công khai chỉ tồn tại trong phiên của người dùng.

Chạy `run_app.cmd` rồi mở Local URL trong trình duyệt. Ở thanh bên chọn **Ket qua thuc nghiem** để xem 24 câu A/B/C đã chấm. Trang mở sẵn test05. Chọn **Đáp án đã duyệt**, rồi mở **Mã lượt và bằng chứng** dưới B và C để giải thích câu so sánh thiếu Python 3.10. Có thể chọn test07 để minh họa lỗi dịch vụ. Trang này đọc trực tiếp gói trên máy sau khi cài môi trường.

## Tra cứu bằng câu hỏi mô tả

Chọn **Hỏi đáp Python 3.12** ở thanh bên để hỏi về `itertools`, `json`, `math`, `pathlib`, `statistics` và `tomllib`. Kho 203 mục API đi kèm mã nguồn. Thử “Nhóm cuối của itertools.batched có thể ngắn hơn n không?”. Chế độ offline hiển thị đoạn gốc. Chế độ Gemini trả lời bằng tiếng Việt và kiểm chứng từng nhận định theo ID nguồn. Thực nghiệm A/B/C về 3.10–3.11 dùng bộ dữ liệu riêng.

Chạy `python -m scripts.evaluate.evaluate_qa312` để kiểm tra nguồn cho 14 ca. Thêm `--live` để thu câu trả lời có trích dẫn và `--case N` để chạy lại một ca cụ thể. Để cập nhật kho từ tài liệu chính thức, chạy `python -m scripts.build.build_qa312`.

Bộ hỏi đáp 3.12 có thể dẫn cả mục API được hỏi và mục định nghĩa tham số mà tài liệu trỏ tới. Ví dụ, `tomllib.loads` dùng định nghĩa `parse_float` trong `tomllib.load` nhưng vẫn đọc chuỗi. `json.dumps` dùng mô tả `allow_nan` và `ensure_ascii` từ `json.dump` và trả về chuỗi. Khi Gemini báo lỗi, đoạn nguồn đã tìm vẫn hiển thị.

Ngày 06/12/2026, kiểm tra offline đạt 8/8 ca. Lượt Gemini đầu trả lời đúng 5/6 câu trong phạm vi. Sau khi bổ sung đoạn nêu quan hệ giữa hai API cùng điều kiện phát sinh ngoại lệ, lượt đánh giá lại trả lời đúng 6/6 câu và từ chối cả hai ca ngoài phạm vi. Với văn bản JSON sai cú pháp, đáp án `JSONDecodeError` dẫn cả `json.loads` và `json.load`. Đây là mẫu phát triển sáu mô-đun.

Ngày 07/12/2026, kiểm tra nguồn đạt 14/14 ca. Lượt Gemini trên cả bộ đạt 13/14 theo tiêu chí của script, với một lần từ chối câu `parse_float`. Sau khi làm rõ yêu cầu trích dẫn hai nguồn và điều kiện phát sinh lỗi trong prompt, lượt chạy lại năm ca JSON và TOML đạt 5/5.

Có thể tra cứu bằng mô tả tiếng Việt như “Làm sao chia iterable thành từng nhóm?” hoặc “Làm sao giữ nguyên chữ có dấu khi xuất JSON?”. Khi mô tả ghi rõ đầu ra là tệp, bộ truy xuất chọn mục `json.dump`.

Dùng `python -m scripts.evaluate.evaluate_qa312 --regression` để chạy 16 ca phát triển về truy xuất theo mô tả và ghép nguồn. Thêm `--live` để kiểm tra độ phủ câu trả lời, trích dẫn cho từng ý và phạm vi áp dụng. Ví dụ, ca đối chứng kiểm tra rằng điều kiện tệp nhị phân của `tomllib.load` chỉ áp dụng cho hàm đó.

Kết quả bộ hồi quy mới đạt 16/16 ca truy xuất offline và 15/16 ca Gemini ở lượt đầu. Ca còn lại bị từ chối vì bản nháp chỉ dẫn mục định nghĩa tham số. Sau khi chuyển đủ hai mục cho bước kiểm chứng, cả năm ca TOML và JSON trong lượt chạy lại đạt tiêu chí.

### Hỏi đáp so sánh Python 3.11 và 3.12

Trong **Hỏi đáp Python 3.12**, chọn **Python 3.11 và 3.12**. Danh mục hỗ trợ đủ 10 chủ đề của màn hình **So sánh API**, gồm `Path.glob`, `Path.rglob`, `random.randrange`, `SafeConfigParser`, `asynchat`, `asyncore`, `imp`, `importlib.abc.Finder`, `pkgutil.ImpImporter` và `pkgutil.ImpLoader`. Có thể hỏi bằng tên API hoặc mô tả cụ thể. Thử “Nâng lên Python 3.12 thì thay imp.find_module bằng gì?” hay “Tìm tệp theo mẫu trong thư mục con và giữ phân biệt hoa thường thì hai phiên bản khác nhau thế nào?”.

Chế độ offline đặt hai mục tài liệu cạnh nhau. Gemini chỉ hiển thị câu trả lời khi cả hai phiên bản đều có kết luận được kiểm chứng với nguồn chính tương ứng. Tài liệu bổ sung về lớp thay thế có thể được dẫn cùng nguồn xác nhận API cũ đã bị gỡ.

Lần đầu, nếu thiếu kho nguồn, chạy `python -m scripts.build.build_compatibility_sources --version 3.11` và `python -m scripts.build.build_compatibility_sources --version 3.12`. Dùng `python -m scripts.evaluate.evaluate_qa_compare_312` để kiểm tra 20 ca, gồm cả câu mô tả, hướng nâng cấp và câu ngoài phạm vi. Thêm `--live` để gọi Gemini và `--case N` để chọn ca cần chạy lại.

Ngày 07/12/2026, kiểm tra offline đạt 9/9. Các lượt Gemini phát hiện hai điểm cần sửa: câu `case_sensitive=False` thiếu tác dụng cụ thể và câu `randrange(10.5)` diễn đạt chưa dứt khoát về `ValueError` ở 3.11. Lượt kiểm tra lại ba ca về hai điểm này và tình trạng `SafeConfigParser` đạt 3/3 với nguồn đúng phiên bản.

Sau khi mở rộng lên 10 chủ đề, kiểm tra offline đạt 20/20. Lượt Gemini trên 10 ca mới đạt 10/10 theo tiêu chí của script, gồm chuyển `imp.find_module` sang `importlib.util.find_spec` và chọn `PathEntryFinder`, `FileFinder` hoặc `SourceFileLoader` theo thao tác. Các ca về lớp thay thế kiểm tra cả tài liệu ghi nhận việc gỡ lẫn tài liệu mô tả lớp được đề xuất.

Ở màn hình **Tra cứu nguồn**, chọn phiên bản và thử “Hàm nào kiểm tra biểu thức chính quy có khớp toàn bộ chuỗi không?”. Khi câu hỏi chứa một tổ hợp thuật ngữ kỹ thuật phù hợp, bộ truy xuất ưu tiên một đoạn từ mục API tương ứng và điền các vị trí còn lại theo độ tương đồng ngữ nghĩa. Hỏi đáp dùng cùng bộ truy xuất. Các chế độ B/C chỉ chọn đoạn áp dụng cho phiên bản được hỏi.

Chạy phép đo offline trên corpus cục bộ để xem vị trí đoạn thuộc mục API đích và các nguồn của từng câu. Số liệu đo độ phủ mục tài liệu trên mẫu phát triển.

```powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_query_expansion --out results/experiments/runs/query_expansion.json
```

### Thử truy xuất kết hợp từ khóa và embedding

`vi_hybrid_v1` dịch các cụm kỹ thuật phổ biến sang tiếng Anh, dùng SQLite FTS5 để xếp hạng đoạn chứa từ khóa rồi gộp thứ hạng với kết quả embedding. Chỉ mục từ khóa được dựng trong bộ nhớ khi gặp câu hỏi phù hợp. Với câu ghi tên hoặc mô tả API đã nhận diện được, hệ thống dùng đường truy xuất theo mục tài liệu của API. [SQLite FTS5](https://www.sqlite.org/fts5.html#the_bm25_function)

Để thử trên giao diện cục bộ, đặt `retrieval_query_expansion` thành `vi_hybrid_v1` hoặc `vi_hybrid_context_v1` trong `config.json`. Chế độ thứ hai tách tối đa bốn vế cho câu hỏi mô tả chưa xác định được API. Sau các kết quả của cả câu, hệ thống dùng ngân sách token còn lại cho kết quả từng vế và các đoạn nối tiếp giữa câu trong cùng mục tài liệu. Số đoạn thực nhận có thể vượt năm đoạn mỗi phiên bản.

Để đo riêng một lượt, chọn chế độ bằng `--query-expansion` trong lệnh dưới đây. [Bộ phát triển 14 câu](data/benchmarks/vietnamese_hybrid_dev_20261202/questions.jsonl) · [Phiếu nguồn của bộ 24 câu](data/benchmarks/vietnamese_holdout_20261202/REVIEW.md)

Với câu hỏi tiếng Việt đối chiếu hai thao tác, dùng `vi_section_compare_v1` trong cấu hình hoặc ở CLI. Chế độ này tìm mục API cho từng vế bằng dấu hiệu mô tả và thứ hạng truy xuất của riêng vế đó. Khi hai vế dẫn đến hai mục khác nhau, mỗi mục được ưu tiên một đoạn trong ngân sách ngữ cảnh hiện có. [Bộ 6 câu đối chiếu](data/benchmarks/vietnamese_section_comparisons/questions.jsonl)

Chế độ thử nghiệm `vi_definition_compare_v1` còn đối chiếu các cụm từ tiếng Anh của từng vế với phần mô tả ở đầu các mục API. Cụm xuất hiện ở ít định nghĩa có trọng số cao hơn. Để đối chiếu hai chế độ trên các cặp API khác, chạy lệnh đánh giá với `--questions data/benchmarks/vietnamese_definition_comparisons/questions.jsonl` và lần lượt chọn mỗi chế độ bằng `--query-expansion`.

Chọn `vi_definition_compare_v2` để tính thêm điểm khi câu mở đầu của định nghĩa mô tả đúng thao tác. Bản này nhận diện các vế về căn bậc hai và căn lề theo độ rộng, đồng thời xét kiểu dữ liệu như số thực, chuỗi hoặc byte.

Với các cặp đổi radian–độ, sin–arcsin, hàm mũ–logarit tự nhiên, tách tên cuối–thư mục của đường dẫn và mã hóa–giải mã văn bản, chế độ này dùng mô tả của cả hai vế để ưu tiên hai mục API theo thứ tự hỏi.

Với câu hỏi mô tả một thao tác, chế độ này cũng tìm trong mục API khi các dấu hiệu về đối tượng và hành vi cùng xác định được một mục. Ví dụ, “xoay hàng đợi hai đầu” dẫn đến `collections.deque.rotate`. Khi hỏi về số cột thừa hoặc thiếu của bản ghi CSV, hoặc về thư mục đích đã tồn tại khi sao chép cây thư mục, bộ truy xuất ưu tiên đoạn mô tả điều kiện và đoạn nối tiếp trong cùng nguồn.

Ở cấu hình mặc định `vi_technical_v2`, câu so sánh bỏ nguyên tiền tố hoặc hậu tố với bỏ ký tự theo tập ở cùng một đầu sẽ ưu tiên hai mục API tương ứng cho `str` hoặc `bytes`. B lọc nguồn theo các phiên bản được hỏi. Trên bộ phát triển 10 câu, lượt đo offline đủ bộ ID nguồn đề xuất ở A tăng từ 0/10 lên 4/10 và ở B từ 0/10 lên 10/10. [Bộ phát triển](data/benchmarks/vietnamese_affix_dev_20261211/questions.jsonl)

Để đo thứ tự nguồn theo từng vế, chạy `scripts.evaluate retrieval` với `--split test --questions data/benchmarks/vietnamese_clause_order/questions.jsonl --allow-draft --query-expansion vi_definition_compare_v2`. Mỗi câu có hai ID trong `ordered_evidence_ids`, tương ứng với hai ý trong `gold_claims`. Báo cáo ghi vị trí của từng ID trong ngữ cảnh thực nhận. Chỉ số `ordered` đếm câu có đủ hai nguồn theo đúng thứ tự tương đối. `top_two` đếm phần trong số đó có nguồn ở đúng vị trí 1 và 2. `reversed` đếm câu đảo thứ tự và `incomplete` đếm câu thiếu ít nhất một nguồn. Các câu chưa gắn nhãn thứ tự vẫn được chấm độ phủ như trước.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.evaluate retrieval --split test --questions data/benchmarks/vietnamese_holdout_20261202/questions.jsonl --allow-draft --query-expansion vi_hybrid_v1 --out results/experiments/runs/vi_hybrid_recheck.json
```

## Demo kiểm tra tương thích mã Python

Với đích **3.12**, nhập `from configparser import SafeConfigParser` hoặc `from imp import reload` vào ô mã rồi bật **Xem trước bản vá**. Bộ quét giữ tên cục bộ đang được dùng và hỗ trợ ba API từ `imp` gồm `reload`, `cache_from_source` và `source_from_cache`. Với import mô-đun, bản xem trước cần xác định được bí danh và một mô-đun thay thế dùng chung cho các API quan sát được. [Bảng chuyển đổi Python 3.12](https://docs.python.org/3.12/whatsnew/3.12.html#imp)

Câu lệnh hỗn hợp như `from imp import reload as again, cache_from_source as cache` được tách theo mô-đun đích. Bản xem trước giữ bí danh, thứ tự import và chú thích, kể cả với danh sách import nhiều dòng.

Khi một tệp có nhiều cảnh báo thuộc nhóm hỗ trợ, bật **Xem trước bản vá cả tệp** để gộp các sửa đổi độc lập. Với ZIP, bật **Xem trước bản vá gộp cho ZIP** rồi tải một tệp `.diff` cho gói đang chọn. Diff dùng đường dẫn tương đối tính từ thư mục giải nén và giữ mã hóa, BOM cùng kiểu xuống dòng của từng tệp. Giao diện quét lại trong bộ nhớ và hiển thị số tệp được sửa cùng số cảnh báo trước và sau. Mã gốc vẫn mở trong màn hình quét.

Ở đích **3.12**, dùng **Tạo bản vá theo cảnh báo** trong ô soạn thảo, **Xem trước bản vá cho các tệp Python** khi tải các tệp `.py`, hoặc bảng bản vá gộp cho ZIP. Chọn **Theo tệp** hoặc **Theo cảnh báo** để thu hẹp diff. Bảng **Cảnh báo chưa có bản sửa** ghi tệp, dòng, cột, quy tắc và lý do cho từng cảnh báo đã chọn mà bộ tạo diff chưa xử lý được. Bấm **Kiểm tra bản vá vừa tạo** để áp thử diff đã chọn và quét lại toàn bộ mã nguồn đang dùng cho Python 3.10, 3.11 và 3.12. Có thể tải diff cùng báo cáo JSON của lượt kiểm tra.

Mở **Nạp kế hoạch bản vá JSON** và tải kết quả từ `--patch-plan --format json` cùng mã nguồn tương ứng. Giao diện hiển thị quyết định cũ và kết quả đối chiếu với lượt quét hiện tại. Các hàng khớp nguồn có thể được chọn để tạo lại diff và áp thử. Kế hoạch mới đối chiếu SHA-256 của nội dung tệp. Kế hoạch cũ đối chiếu tệp, vị trí, mã quy tắc và biểu thức đã quét. Dùng ZIP để giữ đường dẫn thư mục khi kế hoạch có tệp lồng nhau.

Tải danh sách sửa thủ công dạng Markdown hoặc CSV trong phần nạp kế hoạch hoặc bảng **Cảnh báo chưa có bản sửa** khi tạo diff. Danh sách ghi vị trí, quy tắc, lý do, gợi ý xử lý và tài liệu Python. Với báo cáo xu hướng, mở **Xu hướng cảnh báo qua các lượt quét**, nạp `compatibility-trend.json` và chọn phiên bản Python cùng quy tắc cần xem.

Để kiểm tra một diff có sẵn, mở **Kiểm tra bản vá .diff**, tải diff lên và bấm **Áp thử và quét lại**. Có thể dùng mã trong ô soạn thảo (UTF-8, tên như ví dụ đang chọn), các tệp Python tải lên hoặc một ZIP giữ đúng cây thư mục. Môi trường chạy Streamlit cần Git. Diff được áp lên bản sao tạm và kết quả hiển thị số cảnh báo trước và sau cho Python 3.10, 3.11 và 3.12. Tải JSON để xem lại danh sách cảnh báo mới và đã xử lý.

Nút **Đối chiếu để nâng cấp** mở nguồn Python 3.11 và 3.12 ngay dưới cảnh báo. Có thể chọn **Hỏi Gemini cách nâng cấp** để nhận giải thích đã kiểm chứng theo từng phiên bản. Gemini nhận câu hỏi dựng từ tên API công khai và tài liệu, còn mã nguồn và tên tệp được xử lý tại chỗ. Ví dụ, `imp.find_module` có hướng chuyển sang `importlib.util.find_spec` trong phần đối chiếu, với bản xem trước dành cho các trường hợp sửa import đơn giản ở trên.

Workflow **Python compatibility** dùng cùng bộ quy tắc để quét tổ tiên chung và commit đầu nhánh pull request cho ba đích 3.10–3.12. Cảnh báo mới hoặc lỗi quét làm kiểm tra thất bại. Artifact `python-compatibility` chứa SARIF và kèm `compatibility.diff` khi có bản vá đã quét lại cho cảnh báo mới ở 3.12.

Mở `run_app.cmd`, chọn **Kiểm tra tương thích** ở thanh bên và chọn Python đích **3.11**. Màn hình nạp sẵn `examples/compatibility/rglob_case.py`. Trong ví dụ, đổi lời gọi ở dòng 18 từ `root.rglob("*.csv", case_sensitive=False)` thành `root.rglob("*.csv")`, rồi nhấn Ctrl+Enter để quét lại.

Bộ quét hỗ trợ Python đích 3.10, 3.11 và 3.12. Chọn ví dụ `version_changes.py` để thử các API mới, `removed_apis.py` để thử API và tham số đã bị gỡ hoặc `syntax_versions.py` để thử cú pháp mới. Mỗi phát hiện có dòng/cột, đoạn mã, gợi ý xử lý và liên kết tài liệu Python. Báo cáo JSON ghi `category: "api"` hoặc `category: "syntax"`. Danh mục nằm trong `src/compatibility/compatibility_rules.py`.

Quy tắc cú pháp phát hiện `except*`, dấu `*` trong chỉ mục và chú thích biến thiên dạng `*args: *Ts` từ Python 3.11. Khi chạy bộ quét trên Python 3.12 trở lên, bộ quét có thể nhận diện thêm câu lệnh `type` và danh sách tham số kiểu trên hàm hoặc lớp. Quy tắc cú pháp áp dụng cho toàn tệp, kể cả nhánh được bảo vệ bằng `sys.version_info`. [Thay đổi Python 3.11](https://docs.python.org/3.11/whatsnew/3.11.html#pep-654-exception-groups-and-except) · [PEP 646](https://peps.python.org/pep-0646/#grammar-changes) · [Thay đổi Python 3.12](https://docs.python.org/3.12/whatsnew/3.12.html#pep-695-type-parameter-syntax)

Tải nhiều tệp `.py` hoặc ZIP mã nguồn để quét cả dự án. Chọn **So sánh 3 phiên bản**, rồi chọn phiên bản và tệp để xem chi tiết. **Tải kết quả JSON** xuất toàn bộ lượt quét, gồm cảnh báo và lỗi theo từng tệp. Giao diện xử lý tối đa 200 tệp Python, 1 MiB mỗi tệp và 20 MiB mã nguồn mỗi lượt. Mỗi ZIP có thể nặng tối đa 16 MiB.

Chọn **So sánh khi đổi phiên bản** để đối chiếu cùng mã nguồn trên phiên bản hiện tại và phiên bản dự kiến. Báo cáo hiển thị cảnh báo phát sinh, cảnh báo đã hết và cảnh báo còn tồn tại. Một cảnh báo được đối chiếu theo tệp, mã quy tắc, dòng và cột. Báo cáo JSON ghi hai phiên bản, số đếm và chi tiết từng tệp trong `comparison`.

Có thể quét tệp, thư mục hoặc ZIP bằng CLI mà không cần model embedding hay Gemini.

```powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility examples/compatibility --target 3.10
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility src --target 3.11 --format json
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility project.zip --target all --format json
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility project.zip --baseline 3.10 --target 3.11 --format json
```

CLI quét đệ quy tệp Python trong thư mục, bỏ thư mục môi trường, cache và Git, đồng thời gộp đường dẫn đầu vào bị lặp. Với ZIP, bộ quét đọc tệp Python trực tiếp trong gói và hiển thị đường dẫn dạng `project.zip!/pkg/module.py`. Giới hạn dung lượng và số tệp của giao diện cũng áp dụng cho từng ZIP trên CLI. Mã thoát **0** là không có phát hiện, **1** là có phát hiện và **2** là có lỗi quét. Khi một tệp lỗi, báo cáo vẫn giữ kết quả các tệp đã quét được. Tệp Python được đọc theo khai báo bảng mã của chính tệp.

Khi dùng `--baseline`, mã thoát **1** chỉ áp dụng khi phiên bản đích có cảnh báo phát sinh. Cảnh báo còn tồn tại vẫn hiện trong báo cáo. Mã thoát **2** ưu tiên nếu có lỗi quét.

### Theo dõi cảnh báo qua các commit

Quét cùng phạm vi từ gốc repo ở hai lần chạy. `--save-snapshot` tạo JSON mới có mã commit Git, trạng thái working tree, phiên bản đích và danh sách cảnh báo. `--against-snapshot` đối chiếu với mốc đã lưu và trả mã **1** khi có cảnh báo mới. Dấu nhận diện dựa vào đường dẫn tương đối, phiên bản, mã quy tắc và token của đoạn mã, nên việc dịch số dòng vẫn giữ được cảnh báo cũ. Dùng `--root` khi gốc báo cáo khác thư mục đang chạy.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility src --target 3.11 --save-snapshot compatibility-base.json
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility src --target 3.11 --against-snapshot compatibility-base.json --format sarif
~~~

`--format sarif` xuất SARIF 2.1.0 ra stdout để lưu dưới dạng artifact CI. Trình xem mã nguồn có thể mở vị trí trực tiếp khi quét cây mã đã giải nén. Tệp bên trong ZIP được biểu diễn bằng đường dẫn của thành viên trong gói. [Định dạng SARIF cho code scanning](https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support)

### Xuất bản vá từ CLI

Thêm `--patch-out` để tạo một tệp diff mới sau khi quét lại các bản sửa Python 3.12. Dùng `--target 3.12` hoặc `--target all`. Khi có `--against-snapshot`, diff chỉ lấy các cảnh báo mới của đích 3.12. Báo cáo và mã thoát vẫn phản ánh mã nguồn trước khi sửa. CLI tạo tệp khi có bản vá phù hợp và báo lỗi nếu đường dẫn đầu ra đã tồn tại.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility src --target all --root . --patch-out compatibility.diff
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility project.zip --target 3.12 --patch-out project.zip.diff
~~~

Diff của cây mã dùng đường dẫn tương đối với `--root`. Với ZIP, quét riêng từng gói để diff dùng đường dẫn tương đối với thư mục giải nén của gói đó. Có thể kiểm tra trước bằng `git apply --check` từ gốc tương ứng.

Lặp `--patch-file PATH` để chọn nhiều tệp hoặc `--patch-rule RULE` để chọn các quy tắc có bản vá tự động. Khi dùng cả hai, cảnh báo phải khớp một tệp và một quy tắc đã chọn. Với ZIP, dùng đường dẫn tệp bên trong ZIP như `pkg/module.py`. Bộ lọc chỉ áp dụng cho phần xuất diff. Báo cáo vẫn giữ toàn bộ phát hiện trong phạm vi quét, và SARIF ghi `filteredOut` cho cảnh báo thuộc quy tắc vá nằm ngoài bộ lọc.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility project.zip --target 3.12 --patch-out selected.diff --patch-file pkg/module.py --patch-rule PY-IMP-REMOVED
~~~

Dùng `--patch-plan` với cùng bộ lọc và snapshot để xem quyết định cho từng cảnh báo Python 3.12 trước khi ghi diff. Bản sửa sẵn sàng (`ready`) đã qua cùng bước quét lại dùng cho `--patch-out`. Kết quả JSON có đường dẫn, vị trí, mã quy tắc và lý do ở `patch.findings`. SARIF ghi quyết định trong thuộc tính bản vá. Mã thoát vẫn phản ánh lượt quét.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility project.zip --target 3.12 --patch-plan --patch-file pkg/module.py --format json
~~~

Thêm `--manual-out manual.md` hoặc `--manual-out manual.csv` để xuất các cảnh báo cần xử lý thủ công. Dùng `--target all` để báo cáo bao gồm cả ba phiên bản Python.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility src --target all --patch-plan --manual-out manual.csv
~~~

### Kiểm tra diff trước khi áp dụng

Dùng `--check-patch` để kiểm tra diff hiện có với các tệp Python trong cây mã hoặc một ZIP. CLI áp thử diff trên bản sao tạm rồi quét trước và sau cho Python 3.10, 3.11 và 3.12. Chế độ này cần Git, hỗ trợ diff văn bản sửa các tệp Python đã có trong phạm vi quét và nhận các interpreter đã khai báo qua `--python-exe`.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility src --root . --check-patch compatibility.diff --format json
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility project.zip --check-patch project.zip.diff
~~~

Mã thoát **0** cho biết diff áp được và lượt quét sau không có cảnh báo mới. Mã **1** phát hiện cảnh báo mới ở ít nhất một phiên bản đích. Mã **2** dành cho lỗi đọc, lỗi áp diff hoặc lỗi quét. Báo cáo JSON có trường `applies` và danh sách cảnh báo mới, đã hết và còn tồn tại theo từng phiên bản.

Trong SARIF, mỗi cảnh báo có `properties["pythonCompatibility/patch"]` với `status`, `reasonCode` và lý do bằng tiếng Việt. Trạng thái `exported` ghi thêm tên tệp diff. Các trạng thái còn lại cho biết cảnh báo cần sửa thủ công (`manual`), nằm ngoài phạm vi xuất hoặc bị lỗi khi xuất (`skipped`), hay chưa được đánh giá bản vá (`notEvaluated`). Các cảnh báo trong cùng một tệp được đánh dấu riêng, kể cả khi diff chỉ sửa được một phần.

Bảng **Summary** của workflow hiển thị số cảnh báo mới, số có bản vá và số cần sửa thủ công. Khi có diff ứng viên, CI áp thử và quét lại cho cả ba phiên bản. Summary ghi số cảnh báo trước và sau, số cảnh báo mới và đã xử lý hoặc bước gặp lỗi. Artifact `python-compatibility` kèm `compatibility-patch-check.json` khi có kết quả kiểm tra và chỉ kèm `compatibility.diff` khi kiểm tra thành công. Tải `compatibility-summary.md` và SARIF để xem danh sách đầy đủ theo tệp nếu Summary vượt giới hạn 100 dòng. Cảnh báo mới so với snapshot vẫn làm bước quét PR trả lỗi kể cả khi có bản vá hợp lệ.

Workflow dùng Python 3.10, 3.11 và 3.12 đã cài để biên dịch mã trong các lượt tạo snapshot, quét PR và áp thử diff. Summary và SARIF ghi phiên bản bộ biên dịch của từng đích đã quét. Bấm vào số dòng trong Summary hoặc `compatibility-summary.md` để mở đoạn mã ở đúng commit đầu PR, kể cả khi PR đến từ fork. [Liên kết cố định đến tệp trên GitHub](https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files)

Trên PR, workflow lấy danh sách tệp `.py` thay đổi từ tổ tiên chung đến commit đầu PR và dùng chung danh sách cho snapshot, lượt quét PR và kiểm tra diff. `compatibility-changes.json` trong artifact ghi hai commit, phạm vi quét, trạng thái Git và đường dẫn trước/sau của từng mục. Với tệp đổi tên, báo cáo giữ cả hai tên và ghi đầu nào được chọn để quét. CLI nhận danh sách qua `--paths-from`, với đường dẫn UTF-8 tương đối với `--root` và mỗi mục kết thúc bằng byte NUL. Tệp chưa có ở một đầu so sánh vẫn nằm trong phạm vi snapshot. PR chỉ sửa tài liệu có thể quét 0 tệp và vẫn có báo cáo. [Cách Git nhận diện tệp đổi tên](https://git-scm.com/docs/git-diff)

GitHub Checks gắn tối đa 10 vị trí cảnh báo mới vào tệp và dòng tương ứng. Các phiên bản Python báo cùng một quy tắc tại cùng vị trí được gộp trong một annotation. Summary và SARIF giữ danh sách đầy đủ. [Annotation của GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#setting-a-warning-message)

Lượt định kỳ quét toàn repo trên nhánh mặc định lúc **02:23 thứ Hai theo giờ Việt Nam** (`19:23 Chủ nhật UTC`). Có thể chạy toàn repo thủ công từ **Run workflow**. Lượt quét toàn repo lưu các cảnh báo trong artifact và chỉ báo lỗi workflow khi có lỗi quét. [Lịch chạy GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

Lượt quét toàn repo thành công lưu `compatibility-snapshot.json` trong artifact `python-compatibility-snapshot`. Workflow tìm lượt định kỳ thành công trước đó trên cùng nhánh có snapshot còn hạn để đối chiếu. Summary và `compatibility-history.json` ghi số trước/sau, chênh lệch, cảnh báo phát sinh và đã hết theo phiên bản Python và mã quy tắc. Bấm vào dòng của cảnh báo phát sinh để mở commit hiện tại, hoặc dòng của cảnh báo đã hết để mở commit dùng làm mốc. Khi phiên bản vá của bộ biên dịch thay đổi, Summary ghi cả hai phiên bản. Lượt đầu chỉ tạo mốc; lượt chạy thủ công có thể đọc mốc định kỳ và lịch sử của nó nằm trong artifact của chính lượt chạy. [Artifact của một lượt workflow](https://docs.github.com/en/rest/actions/artifacts#list-workflow-run-artifacts)

`compatibility-trend.json` lưu lượt hiện tại và tối đa sáu lượt định kỳ có snapshot đọc được từ cùng nhánh. Bảng xu hướng trong Summary dùng các lượt có cùng phạm vi quét, đích Python và bộ phiên bản được biên dịch. Tải JSON để xem số cảnh báo theo từng quy tắc trong Streamlit.

Trên PR và lượt chạy thủ công, bước **Test compatibility workflow paths** chạy các lệnh workflow trong repo Git tạm bằng cả ba interpreter. Bộ test kiểm tra tệp đổi tên, lỗi khi tải snapshot và liên kết cảnh báo tới commit trước/sau. Các lượt gọi GitHub CLI trong bộ test dùng dữ liệu mẫu cục bộ.

Với `import imp as old` và các lời gọi thuộc nhiều mô-đun thay thế, bản vá giữ `old` cho `importlib.reload`, chọn bí danh riêng cho `importlib.util` rồi đổi các chỗ dùng `cache_from_source` và `source_from_cache`. Khi bí danh bị gán lại hoặc được truyền như một đối tượng, cảnh báo chuyển sang xử lý thủ công.

### Kiểm tra bằng interpreter của phiên bản đích

Thêm `--python-exe VERSION=PATH` cho mỗi interpreter cục bộ muốn dùng. CLI xác nhận phiên bản khai báo và biên dịch mã ở chế độ cô lập. Nếu Python đang chạy CLI chưa đọc được cú pháp nhưng interpreter mới hơn đọc được, CLI dùng interpreter đó để tiếp tục quét AST. Các phiên bản không có interpreter tương ứng vẫn dùng quy tắc tĩnh.

Với Python 3.11 đang chạy CLI, lưu ví dụ sau vào `fstrings.py` để đối chiếu cú pháp f-string giữa 3.11 và 3.12. [Thay đổi f-string Python 3.12](https://docs.python.org/3.12/whatsnew/3.12.html#pep-701-syntactic-formalization-of-f-strings)

~~~python
record = {"key": "value"}
label = f"{record["key"]}"
~~~

~~~powershell
.\.venv\Scripts\python.exe -m scripts.audit.check_compatibility fstrings.py --target all --format json --python-exe "3.12=C:\Python312\python.exe"
~~~

Bộ quét phân tích mã mà không thực thi mã nguồn. Các quy tắc API nhận diện import có bí danh, phép gán Path đơn giản và phạm vi tên trong hàm, lớp và comprehension. Nếu không có bộ phân tích nào đọc được tệp, báo cáo ghi lỗi quét cùng phiên bản Python đã dùng. Danh sách **Phạm vi kiểm tra và tài liệu** trên giao diện liên kết đến tài liệu của từng quy tắc.

### Giải thích cảnh báo với tài liệu Python 3.12

Chạy lệnh sau một lần để dựng chỉ mục nguồn cục bộ cho các cảnh báo có mốc thay đổi ở Python 3.12. Dùng `--refresh` khi cần cập nhật từ tài liệu chính thức.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.build.build_compatibility_sources
~~~

Chọn **Giải thích với tài liệu Python 3.12** dưới cảnh báo để xem đúng mục nguồn, chẳng hạn mốc thêm `case_sensitive`, gỡ `SafeConfigParser` hoặc đổi kiểu đối số của `randrange`. Đọc các đoạn đã tải không cần Gemini. Khi chọn **Hỏi Gemini về cảnh báo**, ứng dụng gửi nội dung quy tắc cùng các đoạn nguồn đã chọn và chỉ hiển thị lời giải thích qua bước kiểm chứng trích dẫn. Mã đang quét và tên tệp không nằm trong yêu cầu gửi Gemini. [Ghi chú Python 3.12](https://docs.python.org/3.12/whatsnew/3.12.html) · [Tài liệu pathlib](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.glob)

Snapshot `data/corpus/index/compatibility_312.json` lưu URL và mã băm của mỗi trang nguồn.

### Đối chiếu tài liệu Python 3.11 và 3.12

Tải thêm các mục tài liệu Python 3.11 để xem nguồn hai phiên bản cạnh nhau. Lệnh lưu chỉ mục riêng tại `data/corpus/index/api_compare_311.json`.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.build.build_compatibility_sources --version 3.11
~~~

Trong **So sánh API**, chọn cặp **3.11 và 3.12** rồi chọn một trong 10 API đã đối chiếu. Bạn cũng có thể mở **Đối chiếu với Python 3.11** ngay dưới một cảnh báo có nguồn Python 3.12 tương ứng. Hai luồng dùng cùng danh mục tài liệu và chạy offline sau khi tải. Ví dụ, `random.randrange(10.0)` còn được chuyển kiểu ở 3.11 dù phép chuyển đã bị đánh dấu deprecated, rồi báo `TypeError` ở 3.12. [Tài liệu Python 3.11](https://docs.python.org/3.11/library/random.html#random.randrange) · [Tài liệu Python 3.12](https://docs.python.org/3.12/library/random.html#random.randrange)

## Trạng thái bàn giao

Ứng viên ngày **30/11/2026** đã được giải nén và cài bằng `setup.ps1` hai lần trong môi trường Python mới trên cùng máy Windows. Có **85/85 gói đúng khóa**, **356/356 test đạt**, truy xuất offline bằng model đóng gói và HTTP 200 khi khởi động Streamlit. Biên bản ghi SHA-256 của ZIP cùng mã băm của từng tệp mã nguồn ứng viên.

Trạng thái cập nhật ngày **26/11/2026**: đã kiểm tra cài mới từ tệp khóa với **85/85 thư viện khớp phiên bản**, **136/136 kiểm thử đạt**, **7 luồng giao diện đạt** trên bản giải nén và Streamlit trả HTTP 200. [Biên bản cài mới](results/audits/clean_install_20261126.json) · [Trạng thái đầy đủ](docs/PROJECT_STATUS.md)

Đã nghiệm thu ngày 26/11 trên mã `a716831`: hỏi chế độ C bằng Gemini thật, dừng/khởi động lại Streamlit rồi mở đúng kết quả và nguồn đã lưu, kiểm tra bộ lọc cùng 37 mục lịch sử qua 2 trang. Lượt hỏi thật không phát sinh lỗi dịch vụ; để kiểm tra nút thử lại, một lỗi 503 được mô phỏng trong nhật ký riêng rồi phục hồi bằng Gemini thật, giữ nguyên B. Tổng cộng 3 lần gọi HTTP thật, không phát hiện lỗi cần sửa trong các luồng đã chạy. Thao tác giao diện dùng AppTest; chưa kiểm tra hình ảnh qua trình duyệt. [Biên bản nghiệm thu](results/audits/acceptance_ui_20261126.json)

Mã nguồn cho thu thập, chia đoạn, embedding, A/B/C, giao diện, nhật ký, đóng băng và đánh giá đã được triển khai. Bản phát hành `release-2026-11-25` ở commit `69e9a30` đã đóng gói và kiểm tra khởi động từ thư mục giải nén.

Corpus đang hoạt động gồm **933 trang HTML**, **80.803 chunk**, chỉ mục **384 chiều**: Python 3.10 có 461 trang, Python 3.11 có 472 trang. Ánh xạ bổ sung từ HTML gốc giúp **102/102** truy vấn API mẫu tìm đúng chủ thể, gồm ba ca trước đây thiếu anchor riêng; tập C API mới đạt **48/48** truy vấn có đủ chữ ký và khối mô tả đầu. Bộ 36 câu nhiều ý vẫn lấy đủ nguồn, không đổi chunk/vector hoặc dữ liệu frozen. Đây là kiểm tra truy xuất offline, chưa phải điểm chất lượng đáp án C API. [Biên bản mở rộng](results/audits/corpus_expansion_20261126.json) · [Kiểm tra ánh xạ ký hiệu](results/audits/symbol_map_final_20261127.json)

Bộ gốc **3 trang, 368 chunk** vẫn được giữ nguyên trong snapshot cục bộ và là dữ liệu của các thí nghiệm ngày 24–25/11 cùng gói ngày 25/11. Các bảng điểm cũ không mô tả chất lượng corpus 933 trang.

Bộ dev đã duyệt 12/12 câu. Bộ test đã duyệt 24/24 câu và đã đóng băng cho phép so sánh A/B/C. Đề xuất 100 câu, chia 40/60, là kế hoạch mở rộng. [Trạng thái thực nghiệm](docs/PROJECT_STATUS.md)

Đã tạo thêm bộ **40 câu trên 12 nhóm API** cho corpus 933 trang: 12 dev và 28 test, rà soát nguồn bởi Codex. Lượt Gemini thật chạy đủ 28 câu/84 bản ghi, 73 lần gọi HTTP, không lỗi dịch vụ. Codex chấm nghiêm 24 câu có đáp án: **A 16/24, B 18/24, C 18/24**; bốn câu chính sách đều đúng. Đây là điểm thăm dò chưa được người duyệt độc lập xác nhận, không thay điểm cũ. [Kết quả và lỗi cụ thể](results/experiments/expanded28_20261126.md) · [Giao thức và bộ dữ liệu mở rộng](data/benchmarks/expanded_20261126/)

Hồi quy ngày 27/11 đã sửa chọn nguồn theo từng vế, giữ thông tin tham số/giá trị và nối các đoạn bị cắt. B lấy đủ bộ ID nguồn ở **36/36** câu có đáp án của tập mở rộng. Gemini trả lời đủ ý cho **9/9** câu lru_cache, bisect_left, asdict ở B; C cuối giữ cả 9 và chặn hai bản asdict cũ thiếu loại được xử lý đệ quy. Đây là hồi quy trên câu đã dùng phát triển; A còn thiếu nguồn đúng phiên bản và kết quả đóng băng cũ giữ nguyên. [Biên bản hồi quy](results/audits/multifact_20261127.json) Bộ kiểm thử tại mốc này đạt 231 ca.

Đề xuất gốc gồm **36 câu về 12 sự kiện thay đổi thực giữa 3.10 và 3.11**, chia 12 dev/24 test theo 8 họ module. Mỗi câu có nguồn, đáp án sự kiện và phiếu duyệt; 12 ghi chú New/Changed được chọn để kiểm tra phạm vi lịch sử. Theo corpus nền chưa có lịch sử, 26 câu đủ nguồn và 10 câu thiếu bằng chứng. Bộ đề xuất gốc giữ trạng thái trước duyệt; bản đáp án đã chốt và lượt chạy mới được mô tả bên dưới. [Mở bộ đề và phiếu duyệt gốc](data/benchmarks/version_differences_20261127/REVIEW.md) · [Kiểm tra dữ liệu](results/experiments/version_differences_20261127.json)

`data/benchmarks/version_differences_20261127/dev.jsonl` và `test.jsonl` giữ nhãn theo nguồn hợp lệ hiện tại; `references.jsonl` giữ riêng đáp án đề xuất sau duyệt lịch sử. Người duyệt điền `question_reviews.jsonl` và `history_reviews.json` theo hướng dẫn trong REVIEW.md. Lệnh sau kiểm tra hash, nguồn, chia tập và trạng thái phiếu, không công bố ghi chú lịch sử hay chạy Gemini:

```powershell
.\.venv\Scripts\python.exe -m scripts.build.prepare_version_differences validate
```

Thêm `--require-review` để yêu cầu đủ 36 phiếu câu hỏi và 5 ghi chú bắt buộc đã được duyệt với tên/ngày thật. Bảy ghi chú tùy chọn không chặn bước này. Để tạo đề xuất ở mốc mới, dùng `prepare --out data/version_differences_next`; lệnh từ chối ghi đè thư mục đang có và chỉ tái tạo trên snapshot chưa công bố history_note.

Theo chỉ dẫn tiếp theo của chủ dự án, 5 ghi chú bắt buộc đã được chấp thuận công bố trên **snapshot riêng**, và Codex chốt 36 câu có đáp án. Corpus thử nghiệm có **80.808 đoạn**, giữ nguyên 80.803 đoạn/vector nền và thêm 5 history_note; corpus dùng chung và các kết quả cũ giữ nguyên. Biên bản phân biệt rõ chấp thuận của chủ dự án với việc đối chiếu nguồn/chốt đáp án bởi Codex; 36 câu không được gắn nhãn người chấm độc lập. [Nguồn đã duyệt và gold đã chốt](data/benchmarks/version_differences_approved_20261127/APPROVAL.md)

Đã chạy đủ **108 bản ghi**, tách 12 dev và 24 test, **103 lần gọi HTTP**, không có bản ghi lỗi dịch vụ ở kết quả cuối. Test có trả lời A/B/C lần lượt **15/24, 18/24, 16/24**; đây chưa phải độ chính xác. C dùng đúng bản nháp B cùng lượt. Đã quan sát lỗi đọc deprecated ở random.sample 3.10, C từ chối nhầm câu lựa chọn sqlite3.threadsafety 3.10, và các câu lịch sử chỉ hỏi 3.10 vẫn bị B/C từ chối. [Kết quả và phân tích nguồn](results/experiments/version_differences_run_20261127.json)

Hồi quy sau sửa history_note giữ nguyên dữ liệu trên: **5/5 câu chỉ hỏi 3.10 đã trả lời ở B/C**, cả **15 ca** gồm 3.11 và so sánh đều có trả lời. Ghi chú lịch sử của API được giữ một chỗ trước các đoạn thường/constant; bộ sinh và C hiểu rõ mốc New/Changed, history_targets và nhánh “nếu có”. Thiếu ghi chú hợp lệ vẫn phải từ chối; nguồn ordinary khác phiên bản vẫn bị B lọc và C chặn. Trên 7 đối chứng B/C đều từ chối đúng; A không lọc vẫn có 4 đối chứng suy luận từ ordinary bản mới. Đây là hồi quy phát triển, chưa phải điểm độc lập. [Biên bản và giới hạn](results/audits/history_answer_fix_20261127.json) Bộ kiểm thử tại mốc này đạt 270 ca.

C đã được làm rõ cách chấm câu lựa chọn: “X hay Y” về cùng một thuộc tính có thể được trả lời bằng phương án đúng có nguồn, không cần thêm câu phủ định vế kia. Nếu còn yêu cầu độc lập, so sánh phiên bản hoặc liệt kê đầy đủ thì vẫn phải đáp ứng đủ. C hiện giữ bản B sqlite3.threadsafety 3.10 trả lời “đặt cứng bằng 1”, đồng thời chặn khi thiếu truy vấn SQL được hỏi thêm. Lượt cuối đạt **31/32** ca; 9 bản nhiều ý và 5 bản lịch sử vẫn được giữ. Còn lỗi chấm claim ghép sai “vừa đặt cứng vừa tự đổi theo cấu hình”; các lần thêm prompt chưa xử lý ổn định. Đây là kiểm chứng lại B đã lưu, không phải điểm độc lập; giữ nguyên các lượt chưa đạt và snapshot cũ. [Biên bản hồi quy và giới hạn](results/audits/choice_coverage_20261127.json) Bộ kiểm thử tại mốc này đạt 270 ca.

Bước tiếp theo đã xử lý ca claim ghép còn lọt: C tách cấu trúc rõ chủ thể “vừa X vừa Y”, kiểm chứng riêng từng vế và chỉ giữ claim khi mọi vế supported. Kết quả từng vế nằm trong `verification[].propositions`, đơn vị kiểm chứng nằm ở `verification_units`; B và trích dẫn gốc giữ nguyên. Cùng 32 ca hồi quy đạt **32/32**, bộ kiểm thử đạt **277/277**. Vẫn chỉ một lần gọi C; các cấu trúc khác hoặc phạm vi phủ định/điều kiện chưa rõ được chấm nguyên câu. [Biên bản và giới hạn](results/audits/proposition_verification_20261127.json)

Đã sửa cách đọc deprecated ở `random.sample`: giữ đoạn định nghĩa hiện tại cùng cảnh báo, đánh dấu phạm vi tương lai mà không sửa nguyên văn nguồn, và tính cả metadata vào ngân sách ngữ cảnh. B/C trả lời đúng 3 câu 3.10/3.11/so sánh; 32/32 ca C cũ, 36/36 bộ nguồn và 282/282 kiểm thử đạt. Đối chứng đạt 5/6: C vẫn có lúc coi câu so sánh cũ chỉ nhắc cảnh báo tương lai cho 3.10 là đủ ý. Các lượt từ chối quá mức và suy diễn thiếu nguồn được lưu riêng, không thay bằng probe thành công. [Biên bản và giới hạn](results/audits/deprecation_scope_20261127.json)

Ngày 28/11, C bổ sung kiểm tra kết luận hiện tại cho từng phiên bản trong câu so sánh về nhận đầu vào. Đáp án chỉ thuật lại cảnh báo/tương lai không được tính là kết luận; giữ riêng đánh giá ngữ nghĩa ban đầu và danh sách phiên bản còn thiếu. Ca so sánh random.sample cũ bị chặn cả 3 lượt Gemini, 3 đáp án đúng vẫn được giữ. Phát lại offline khớp nguyên system/schema/payload đạt 43/43 ca; đó là phản hồi cũ được đánh dấu offline, không phải lượt Gemini mới. Lượt gốc dừng vì hết hạn mức ngày, để lại 2 đối chứng mới cần gọi thật. [Biên bản và giới hạn](results/audits/current_behavior_coverage_20261128.json)

Ngày 29/11 đã chạy bổ sung và đối chiếu đủ **2/2 đối chứng bằng Gemini thật**: giữ đáp án kết luận hiện tại cho cả hai phiên bản, từ chối đáp án chỉ nhắc cảnh báo tương lai và ghi thiếu kết luận ở cả 3.10 lẫn 3.11. Tổng 3 lần gọi gồm 2 thành công và 1 lỗi 503; chỉ ca lỗi được thử lại, B/nguồn/prompt/schema giữ nguyên. Lượt hẹn cũ không tự chạy do tiến trình chờ không còn hoạt động; kết quả và lỗi từng lần được lưu riêng, không thay điểm cũ hay kết quả offline. Đây là nghiệm thu phát triển, chưa phải điểm độc lập. [Biên bản hai ca](results/audits/current_behavior_supplement_review_20261128.json)

Trong lúc chờ hạn mức, đã chuẩn bị thêm 9 câu phát triển và 12 claim đối chứng về deprecated ở randrange/shuffle, có nguồn và phiếu duyệt. Truy xuất offline đủ 9/9 bộ nguồn; tại mốc này chưa gọi mô hình hay kích hoạt gold. Chẩn đoán cũ còn bỏ sót kết luận “đã bị loại bỏ” ở shuffle; chẩn đoán được giữ nguyên, kết quả sửa ngày 29/11 ghi riêng bên dưới. [Biên bản offline](results/audits/deprecation_transfer_20261128.json)

Đã rà soát theo nguồn toàn bộ 108 bản ghi gốc và tổng hợp lỗi, không gọi Gemini: nội dung đúng/đủ A/B/C là 24/36, 25/36, 24/36; đủ căn cứ ngay trong ID được mỗi claim dẫn là 22/36, 23/36, 22/36. C giữ 4 B sai/thiếu ý, chặn đúng 1 B thiếu ý và chặn nhầm 1 B đúng. Đây là nhận xét Codex trên tập phát triển đã biết, chưa phải điểm độc lập; kết quả sửa sau và điểm chính thức cũ giữ riêng. [Rà soát đáp án](results/audits/answer_audits/version_differences_20261128/answer_review.html) · [Bảng lỗi A/B/C](results/audits/answer_audits/version_differences_20261128/error_matrix.html) · [Số liệu và giới hạn](results/audits/version_diff_review_summary_20261128.json)

Ngày 28/11 đã chuẩn bị 14 cặp / 28 đối chứng cho lỗi khẳng định “mọi ISO 8601” nhưng bỏ ngoại lệ ở date/datetime.fromisoformat, kèm nguồn và 14 phiếu chờ duyệt. Có đối chứng câu hỏi hẹp để tránh bắt liệt kê ngoại lệ không cần thiết; 8 mẫu chạy đúng trên Python 3.11.17. Tại mốc chuẩn bị chưa chạy C/Gemini hay kích hoạt gold, mã niêm phong được giữ nguyên. [Xem từng cặp và nguồn](data/benchmarks/iso8601_qualifier_controls_20261128/preview.html) · [Dữ liệu kiểm chứng](data/benchmarks/iso8601_qualifier_controls_20261128/validation.json)

Ngày 29/11 đã sửa C bằng hướng dẫn giữ lượng từ/điều kiện và kiểm tra hẹp trên chính nguồn claim dẫn: định nghĩa nêu ngoại lệ bác bỏ khẳng định nhận mọi dạng; ví dụ thành công chỉ cho phép kết luận thiếu bằng chứng khi suy rộng. Lượt xác nhận mã cuối đạt **28/28** bằng Gemini thật: giữ 14 đáp án đúng/có phạm vi phù hợp, chặn 14 đáp án sai hoặc quá rộng, với 28 lần gọi. Có 3 nhãn Gemini được điều chỉnh bởi kiểm tra nguồn, giữ nguyên đánh giá gốc trong `semantic_verdict`. Chỉ sửa prompt từng đạt 25/28; các lượt trước được lưu riêng, tổng 85 lần gọi trong phát triển. C không đòi liệt kê ngoại lệ cho câu hỏi hẹp; câu có miền đã giới hạn vẫn được chấm ngữ nghĩa. B/nguồn/gold/frozen giữ nguyên, 306/306 kiểm thử đạt. Đây là hồi quy phát triển, chưa phải điểm độc lập hay kiểm tra truy xuất. [Biên bản và giới hạn](results/audits/iso8601_qualifier_fix_20261129.json)

Đã sửa kiểm tra độ đầy đủ để nhận “đã bị loại bỏ” là kết luận hiện tại; cảnh báo, tương lai, trích dẫn và trường hợp giả định/chưa rõ không được tính tương tự. C vẫn phải kiểm chứng việc loại bỏ bằng nguồn. Shuffle đạt **7/7 ca**, gồm bản so sánh từng bị từ chối nhầm; cả 9 tham chiếu được giữ và hai đối chứng cảnh báo cũ vẫn đạt. Lượt này có 23/23 trạng thái đúng nhưng chỉ **22/23 khớp đủ tiêu chí**: một đối chứng randrange 3.11 bị từ chối đúng với nhãn insufficient thay vì contradicted đề xuất. Tổng 25 lần gọi; phát lại đúng phản hồi ngữ nghĩa cũ cho ISO vẫn 28/28, 0 lời gọi mới. B/nguồn/gold giữ nguyên, 312/312 kiểm thử đạt. Lượt này được giữ nguyên để đối chiếu với bước chuẩn hóa bên dưới. [Biên bản lượt sửa loại bỏ](results/audits/removal_coverage_20261129.json)

Đã chuẩn hóa nhãn randrange: nguồn cùng phiên bản nêu ngoại lệ sẽ đổi từ ValueError sang TypeError cho đúng đầu vào thì claim hiện gây TypeError là contradicted; chỉ có cảnh báo tương lai không nêu trạng thái cũ vẫn chưa đủ để suy ra ngoại lệ hiện tại. C có hướng dẫn và kiểm tra hẹp trên nguồn claim dẫn, giữ riêng đánh giá ngữ nghĩa gốc khi điều chỉnh. Bộ 23 ca cũ đạt **23/23**, ca từng lệch nhãn đạt **3/3** trên cùng B, ISO gọi mới đạt **28/28**; tổng **53/53 lượt C**, 55 lần gọi và 325/325 kiểm thử phần mềm. Một lần Gemini vẫn trả insufficient và được điều chỉnh bằng nguồn, không sửa kết quả cũ. Đây là hồi quy phát triển có lặp, không phải 53 câu độc lập; nguồn/gold/frozen giữ nguyên. [Biên bản và giới hạn](results/audits/exception_transition_20261129.json) [Hướng dẫn chấm](#chấm-điểm-thủ-công)

## 1 Cài môi trường trên Windows

Các lệnh dưới đây dùng **PowerShell**, chạy từ thư mục dự án. Cài Python 3.11 trở lên từ [python.org](https://www.python.org/downloads/windows/) nếu chưa có. Python chạy ứng dụng và hai phiên bản tài liệu được nghiên cứu là hai việc khác nhau.

Trên máy bàn giao, `.venv`, corpus và chỉ mục đã có sẵn: kiểm tra `.env`, chạy `scripts.release.check_environment`, rồi chuyển đến bước 6. Kết nối Gemini hiện đã sinh và kiểm chứng được câu trả lời. Các lệnh cài dưới đây dành cho môi trường mới. Để tái tạo đúng bộ thư viện đã kiểm tra, ưu tiên `requirements.lock.txt`.

```powershell
cd D:\LLM\rag_phien_ban
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe -m pip check
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

Dùng đường dẫn `.venv\Scripts\python.exe` trực tiếp nên không cần đổi ExecutionPolicy hoặc kích hoạt môi trường. `setup.ps1` tự động hóa việc cài nếu máy cho phép chạy PowerShell script; các lệnh trực tiếp ở trên là đủ. `requirements.txt` chứa khoảng phiên bản; `requirements.lock.txt` là danh sách phiên bản thực tế đã cài và kiểm tra. Các phiên bản chính: Sentence Transformers 5.7.0, Google GenAI 2.32.0, Streamlit 1.66.0, NumPy 2.4.6 và BeautifulSoup 4.15.0.

Ngày 26/11/2026 đã kiểm tra cài mới trên Windows, Python 3.11.17: tạo venv sạch và tải thư viện bằng `pip install --no-cache-dir -r requirements.lock.txt`. Đủ 85/85 phiên bản khớp khóa, `pip check` đạt, 136/136 kiểm thử đạt. Bản ZIP bàn giao giải nén lại chạy được 7 luồng giao diện qua AppTest, tra cứu offline bằng model trong gói và khởi động Streamlit trả HTTP 200. Lượt này dùng môi trường mới trên cùng máy Windows; kiểm tra bằng các lệnh trực tiếp, chưa chạy `setup.ps1`. [Biên bản cài mới](results/audits/clean_install_20261126.json)

Mở `.env` bằng trình soạn thảo trên máy. Điền `GEMINI_API_KEY` và `LLM_MODEL` có thật, được tài khoản hỗ trợ. Không gửi khóa trong chat, không đưa vào Git hoặc ảnh chụp. Lấy khóa tại [Google AI Studio](https://aistudio.google.com/apikey). Dự án không tự chọn một model ID có thể đã hết hỗ trợ. Có thể dùng biến môi trường PowerShell thay `.env`; biến môi trường có ưu tiên cao hơn.

```powershell
.\.venv\Scripts\python.exe -m scripts.release.check_environment
```

`check_environment` chỉ cho biết khóa đã được cấu hình hay chưa, không hiển thị giá trị. Lần chạy embedding đầu cần tải model; máy không cần GPU cho bộ nhỏ. Không đặt `temperature=0` mặc định; chỉ sửa `llm_temperature` khi model đã chọn hỗ trợ.

Để kiểm tra tên model bằng khóa đã cấu hình, dùng `python -m scripts.release.list_models`. Model ở lượt chạy thành công mới nhất là `gemini-3.5-flash-lite`. Nếu gặp 404, kiểm tra model và thông báo nhà cung cấp; nếu gặp 403, xử lý quyền project với Google; nếu gặp 503, đó là thông báo quá tải dịch vụ. Không tự động thử nhiều model khi bị từ chối quyền. Khi đổi model giữa các lần thử, chạy mới A/B/C để giữ cùng model, không dùng lại bản nháp B tạo bởi model khác.

`LLM_MIN_INTERVAL_SECONDS` mặc định là 5 giây, giãn thời điểm bắt đầu các yêu cầu Gemini. Các client dùng cùng khóa và model trong một tiến trình chia sẻ lịch gọi này, gồm bước sinh, kiểm chứng và các lần thử lại. Bạn có thể đặt 0..60 giây trong `.env` theo hạn mức tài khoản. Khi chạy nhiều tiến trình, mỗi tiến trình có lịch riêng.

Khi gặp lỗi 500/502/503/504, chương trình chờ tối thiểu 10, 20 rồi 40 giây trước các lần thử lại, cộng một khoảng ngẫu nhiên 0..1 giây. Với 429, chương trình dùng gợi ý chờ từ dịch vụ; khi thiếu gợi ý, thời gian chờ là 60 giây. Lịch chung cũng ghi nhận thời gian chờ sau lỗi cuối cùng để yêu cầu kế tiếp chờ đủ. `LLM_MAX_ATTEMPTS` mặc định là 3 và cho phép 1..4. Mỗi lần gọi thực tế được đếm trong usage; usage của lượt thất bại chưa biết được ghi `usage_complete=false`.

`LLM_TOTAL_TIMEOUT_SECONDS` mặc định là 180 giây cho mỗi bước sinh hoặc kiểm chứng, gồm cả thời gian chờ lịch gọi và các lần thử lại. Timeout của từng lần gọi được giảm theo ngân sách còn lại. Khi dịch vụ yêu cầu chờ lâu hơn ngân sách, ứng dụng trả lỗi và cho phép người dùng thử lại sau.

## 2 Kiểm thử trước khi tải dữ liệu

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m scripts.audit.test_project
.\.venv\Scripts\python.exe -m scripts.release.demo_offline
```

`scripts.audit.test_project` chạy cùng bộ kiểm thử và lưu kết quả vào `results/audits/software_tests.json`, `results/audits/test-output.txt`. Demo offline dùng test double cho vector và LLM để xác nhận A/B/C nối được với nhau. Nó không trả lời câu hỏi Python thật. Các kiểm thử không gọi API trả phí.

Trên pull request, job **Offline software tests** chạy `unittest discover` bằng Python 3.11 và cài các thư viện cần cho kiểm thử theo `requirements.lock.txt`. Ba ca tích hợp cần đủ trình thông dịch Python 3.10, 3.11 và 3.12 chạy riêng trong job quét tương thích. [Workflow](.github/workflows/compatibility.yml)

Có thể kiểm tra nhánh hỏi lại bằng CLI mà chưa cần model/API/corpus:

```powershell
.\.venv\Scripts\python.exe -m scripts.release.ask 'Hướng dẫn dùng asyncio.TaskGroup' --compare
```

Kết quả mong đợi: A/B/C đều `clarify`, không gọi LLM. Nếu thiếu `.venv`, Python 3.8 hiện có chạy được các kiểm thử lõi dùng thư viện đã có; không dùng Python 3.8 để cài/chạy ứng dụng đầy đủ.

## 3 Thu thập bản nhỏ hoặc dùng corpus đầy đủ

Máy hiện tại đã có corpus đầy đủ và chỉ mục sẵn dùng; không cần chạy lại các bước dựng dữ liệu để mở ứng dụng. Lệnh dưới đây dành cho bản nhỏ ban đầu. Quy trình dựng kho đầy đủ nằm ở mục 4.

```powershell
.\.venv\Scripts\python.exe -m src.retrieval.collect
```

`data/sources/sources.json` chứa ba trang thật: tomllib 3.11, asyncio-task 3.10 và 3.11. Không có trang tomllib 3.10 giả. Bộ thu thập kiểm tra HTTP, Content-Type, URL cuối, phiên bản trong tiêu đề và nội dung chính. HTML nguyên bản lưu dưới `data/sources/raw/`, tên chứa mã băm; manifest lưu nguồn, phiên bản, URL, thời điểm và SHA256. Trang lỗi được ghi trong `results/audits/collect_errors.json` và không được công bố vào manifest mới.

Chạy lại lệnh sẽ dùng snapshot đã có nếu mã băm khớp. `--refresh` chỉ dùng khi chủ đích tạo bản dữ liệu mới; không dùng giữa các lần thực nghiệm đã đóng băng.

## 4 Chia đoạn và rà soát ghi chú lịch sử

Kho mở rộng từ archive chính thức có quy trình riêng, thực hiện trong snapshot trước khi kích hoạt:

```powershell
.\.venv\Scripts\python.exe -m scripts.build.expand_corpus download
.\.venv\Scripts\python.exe -m scripts.build.expand_corpus build
.\.venv\Scripts\python.exe -m scripts.audit.check_expanded_corpus
.\.venv\Scripts\python.exe -m scripts.build.expand_corpus activate
```

Quy trình này bắt đầu từ bộ dữ liệu gốc đang có, giữ snapshot tại `data/corpus/corpora/baseline_20261126`, dựng bản mới tại `data/corpus/corpora/full_20261126`, giữ nguyên ba HTML và các đoạn đã dùng chấm điểm. `data/sources/sources_full.json` là danh sách URL của kho đầy đủ. Nguồn bổ sung lấy từ [archive Python 3.10](https://docs.python.org/3.10/download.html) và [archive Python 3.11](https://docs.python.org/3.11/download.html), gồm library, reference, tutorial, HOWTO, FAQ, C API, extending, using, installing/distributing, distutils, glossary và ghi chú phát hành đúng phiên bản. Không đưa các trang chỉ mục toàn cục, tài nguyên giao diện và lịch sử phát hành của các phiên bản khác vào chỉ mục.

Ghi chú quá dài được tách thành các đoạn nguồn thường có mapping và giữ nguyên bản đầy đủ để rà soát; không tự công nhận ghi chú lịch sử đã được người duyệt. Chữ ký API đầy đủ vẫn nằm trong metadata và văn bản cha khi cần dùng tiền tố ngắn hơn cho embedding. Lập chỉ mục theo batch có tiến độ và kiểm tra số chiều, không cắt đầu vào vượt cửa sổ mô hình. Snapshot gốc và snapshot đang dựng được loại khỏi Git và khỏi gói bàn giao để tránh nhân đôi dữ liệu; gói chỉ mang corpus đang hoạt động.

Để quay về corpus gốc đã lưu:

```powershell
.\.venv\Scripts\python.exe -m scripts.build.expand_corpus activate --snapshot data/corpus/corpora/baseline_20261126
```

Lệnh `build` mới lưu cả bản đồ ký hiệu API và SHA-256 của nó trong snapshot đầy đủ. Khi kích hoạt, chương trình dùng bản đồ ghi trong danh mục của snapshot. Các snapshot cũ như `baseline_20261126` và `full_20261126` thiếu mục này vẫn tra cứu được ngay sau khi chuyển. Nếu cần thêm ánh xạ ký hiệu cho một snapshot cũ, chạy `scripts.build.build_symbol_map` trên corpus đang hoạt động sau khi kích hoạt.

```powershell
.\.venv\Scripts\python.exe -m src.retrieval.chunk
.\.venv\Scripts\python.exe -m scripts.audit.review_history
```

Mô hình mặc định là `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Chương trình đọc `model.max_seq_length` và tokenizer thật. Mục/hàm/lớp được giữ thành đơn vị cha; đoạn con chứa chủ thể, chữ ký, mapping về cha. Code giữ xuống dòng và thụt lề. Ghi chú vừa cửa sổ có đoạn nguyên khối; ghi chú chưa duyệt quá dài được chia có mapping, giữ nguyên nội dung đầy đủ trong danh sách ứng viên. Nếu một ghi chú lịch sử đã duyệt vượt cửa sổ, chương trình dừng để chọn mô hình dài hơn. Corpus mới có 7.488 ứng viên chờ duyệt, trong đó 144 ghi chú cần chia; chưa công bố history_note nào.

Revision đã cố định trong config là `e8f8c211226b894fcb81acc59f3b34ba3efd5f42`; giới hạn thực tế là 128 token. Cache nằm trong `.cache/huggingface` của dự án. Bước chia đoạn được phép tải model; bước hỏi/lập chỉ mục chỉ nạp bản đã có để tránh âm thầm đổi model. Nếu Xet bị đứng trên Windows, dự án mặc định dùng HTTPS tiêu chuẩn; không cần HF token để tải model công khai này.

`chunk_tokens=100` là mục tiêu cho đoạn thông thường; ghi chú nguyên khối có thể dài hơn mục tiêu nhưng không vượt `max_seq_length`. Đoạn mã rất dài có thể trải qua nhiều chunk; xem `parents.jsonl` để đọc toàn bộ mã. Không sao chép một chunk giữa dòng rồi coi đó là chương trình hoàn chỉnh.

Đọc `data/corpus/history_review_draft.json`, mở URL gốc và đối chiếu chủ thể, nội dung, phiên bản. Chỉ giữ các ghi chú thật sự cần dùng; không duyệt hàng loạt mọi ghi chú. Với một mục đã kiểm tra:

- Giữ nguyên `candidate_id`, `text`, `source_sha256` và URL của nguồn gốc.
- Điền `history_targets`, chẳng hạn `["3.10", "3.11"]` **chỉ khi nguồn hỗ trợ sự kiện lịch sử đó**.
- Đổi `review_status` thành `human_reviewed`, điền `reviewer` và `reviewed_at` thực tế.
- Lưu các mục đã duyệt thành mảng JSON trong `data/corpus/history_reviews.json`.

Chạy lại `src.retrieval.chunk` sau khi duyệt. Không dùng đáp án tập test để gán nhãn lịch sử. Khi chưa có ghi chú được duyệt, B/C có thể trả `insufficient_evidence` cho câu hỏi về tính năng chưa xuất hiện ở bản cũ; đó là hành vi chủ đích.

## 5 Lập chỉ mục và kiểm tra tìm kiếm

Trong ứng dụng, chọn **Tra cứu nguồn** để nhập câu hỏi và xem trực tiếp các đoạn tài liệu đúng phiên bản. Chức năng này dùng chỉ mục và embedding cục bộ, chạy được khi Gemini mất kết nối.

Với `retrieval_ranking=api_anchor_context`, hệ thống ưu tiên các đoạn thuộc mục tài liệu khớp tên API trong câu hỏi, xếp theo cosine trong mỗi mục. Ví dụ, `asyncio.wait_for` khớp trực tiếp với mục cùng tên. Cách viết ngắn `wait_for()` được dùng khi nó xác định duy nhất một API trong chỉ mục. Hệ thống lấy xen kẽ hai đoạn đầu của mỗi API, bổ sung đoạn tiếp nối khi câu bị ngắt, rồi tiếp tục lấy các đoạn còn lại trong các mục khớp tên trước khi lấy nguồn ở mục khác. B/C lọc phiên bản trước khi xếp hạng và vẫn giới hạn năm đoạn mỗi phiên bản cùng ngân sách ngữ cảnh. Trường `score` trong log là điểm cosine. Cấu hình cũ thiếu khóa này dùng cách xếp hạng cosine ban đầu.

Với câu nhiều ý, hệ thống còn xếp hạng từng vế và ưu tiên cặp tham số/giá trị cùng phần đầu định nghĩa. Tệp tùy chọn `data/corpus/index/api_symbols.json` ánh xạ chữ ký C API, alias và mô tả không có anchor riêng tới khoảng văn bản trong các đoạn hiện có. Với phương thức trong bảng, ánh xạ giữ cả dòng thao tác và đoạn xác nhận lớp triển khai các thao tác đó. Phần định nghĩa/bằng chứng áp dụng được ưu tiên trước các ví dụ điểm cao. URL và ID trích dẫn gốc giữ nguyên; ánh xạ không tạo nguồn hay suy diễn quan hệ không được tài liệu nêu.

Khi có history_note đã duyệt thuộc API được hỏi và áp dụng cho bản đích, chế độ api_anchor_context giữ một chỗ cho ghi chú đó trước nguồn thường và các hằng số được nhắc trong câu. history_targets xác định bản được chứng minh, còn source_version là bản tài liệu ghi lại sự kiện. Ghi chú thêm chính API ở bản mới có thể chứng minh API chưa có trong module chuẩn ở bản cũ đã duyệt; ghi chú thêm một tham số không chứng minh cả API chưa có. Khi API chưa tồn tại, phần “nếu có thì dùng thế nào” không áp dụng. Quy tắc này được kiểm tra trên snapshot có 5 ghi chú đã duyệt; corpus chung chưa được kích hoạt các ghi chú đó.

Để đối chiếu hai cách xếp hạng trên cùng tập đã duyệt, chạy các lệnh dưới đây. Chỉ số đếm câu có đủ ít nhất một bộ nguồn chuẩn trong các đoạn thực sự được gửi sau khi áp dụng ngân sách ngữ cảnh. Dùng `--out <file.json>` để lưu ID và thứ hạng theo từng câu.

Nếu câu hỏi chưa ghi tên đầy đủ hoặc lời gọi hàm, chế độ `api_anchor_context` nhận diện tên ngắn dạng từ riêng như `shield` khi tên đó xác định duy nhất một API trong corpus. Tên đầy đủ và lời gọi hàm có ưu tiên cao hơn các từ đơn. Với câu so sánh, bước sinh yêu cầu mỗi phiên bản có nhận định và nguồn hỗ trợ tương ứng; khi thiếu căn cứ cho một phiên bản, hệ thống trả thiếu bằng chứng.

Schema gửi cho Gemini giới hạn `evidence_ids` vào đúng ID nguồn đã cấp và `applies_to` vào phiên bản được hỏi. Sau khi nhận phản hồi, chương trình tiếp tục kiểm tra cấu trúc và mã nguồn trích dẫn trước khi công bố câu trả lời.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate retrieval --split dev --ranking cosine
.\.venv\Scripts\python.exe -m scripts.evaluate retrieval --split dev --ranking api_anchor
.\.venv\Scripts\python.exe -m scripts.evaluate retrieval --split dev --ranking api_anchor_context
```

```powershell
.\.venv\Scripts\python.exe -m src.retrieval.retrieve
.\.venv\Scripts\python.exe -m scripts.build.build_symbol_map
.\.venv\Scripts\python.exe -m src.retrieval.retrieve --query 'tomllib trong Python 3.11 có ghi TOML không?' --version 3.11 --mode B
.\.venv\Scripts\python.exe -m scripts.audit.inspect_corpus --contains 'New in version 3.11' --parent
.\.venv\Scripts\python.exe -m scripts.audit.check_data
```

Mỗi vector tương ứng chính xác một `chunk_id`. Metadata chỉ mục lưu mã băm chunks/vector, thứ tự ID, model, revision và tokenizer. Dữ liệu hoặc thứ tự bị thay đổi làm chương trình từ chối dùng chỉ mục cũ. Khi đổi model hoặc chunk, chạy lại cả `src.retrieval.chunk` và `src.retrieval.retrieve`.

Sau khi đổi corpus/chỉ mục, chạy lại `scripts.build.build_symbol_map` để cập nhật ánh xạ. Nếu tệp ánh xạ đang có không khớp hash chunks/parent/manifest hoặc chỉ mục, hệ thống từ chối dùng và yêu cầu dựng lại. Khi chưa có tệp, tra cứu dùng các anchor đã trích như trước. Hash ánh xạ tham gia định danh corpus và cache Streamlit; `scripts.evaluate freeze` cũng ghi tệp này để ràng buộc thí nghiệm mới.

B lọc tập ứng viên trước top-k. Với so sánh, B lấy tối đa 5 đoạn mỗi phiên bản rồi khử trùng; A lấy tối đa 10 toàn kho. Hai bên có chung ngân sách serialized evidence, được đếm bằng tokenizer embedding. Đây là thước đo ngữ cảnh nhất quán để so sánh, **không phải** số token tính tiền của Gemini. Token thực nhận từ API được ghi riêng trong log. Điểm cosine chỉ dùng xếp hạng, không phải xác suất đúng.

Ngân sách hiện tại là 1.500 token cho một phiên bản và 3.000 token khi so sánh, áp dụng giống nhau cho A/B/C. Đã điều chỉnh trên câu phát triển vì mức 1.000 token cũ loại đoạn xếp thứ 5 dù tổng năm đoạn chỉ dài 1.057 token; đoạn bị loại chứa câu phủ định quyết định đáp án. Đây là điều chỉnh dev, không phải kết quả cải thiện trên test độc lập.

## 6 Chạy A B C và giao diện

```powershell
.\.venv\Scripts\python.exe -m scripts.release.ask 'tomllib trong Python 3.11 có ghi TOML không?' --versions 3.11 --compare
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Có thể mở `run_app.cmd` để chạy giao diện. Bản bàn giao đã kiểm tra server local và biểu mẫu; Browser tích hợp không khả dụng nên chưa kiểm tra ảnh chụp giao diện trong Browser.

Streamlit sẽ hiển thị URL local của ứng dụng. Giao diện có câu hỏi, phiên bản, A/B/C, nguồn, trích đoạn, điểm truy xuất và verdict. Chọn chạy cả ba để B/C dùng cùng một bản nháp. Nếu bạn tự bấm B rồi C ở hai lượt độc lập, mỗi lượt có thể sinh khác nhau; không dùng cách đó để so sánh thực nghiệm.

Ở chế độ C, bộ kiểm chứng đọc câu hỏi gốc cùng các nhận định và bằng chứng của B trong một lần gọi. Trường `question_coverage` ghi bản nháp đã trả lời đủ yêu cầu hay chưa và lý do. Khi bản nháp bỏ sót điều người dùng hỏi, C trả `insufficient_evidence`. Có thể mở **Chi tiết truy xuất và kiểm chứng** để xem lý do cùng kết quả chấm từng nhận định.

Nếu B đã có câu trả lời và C gặp lỗi dịch vụ tạm thời, nhấn **Thử lại kiểm chứng** để tiếp tục với đúng bản nháp và nguồn đã lưu. Mỗi lần thử có mã lượt mới dẫn về lượt C trước đó. Usage hiển thị cộng cả các lần kiểm chứng đã thất bại; log vẫn giữ từng lượt. Khi đổi model hoặc cấu hình, ứng dụng yêu cầu chạy lại câu hỏi.

Nếu A hoặc B lỗi dịch vụ tạm thời ở bước sinh, nhấn **Thử lại tạo câu trả lời**. Ứng dụng dùng đúng câu hỏi, phiên bản và nguồn đã lưu, kể cả khi ô nhập đang có nội dung sửa nhưng chưa gửi. Thử lại A giữ nguyên kết quả B/C; thử lại B sẽ kiểm chứng C từ bản B vừa tạo nếu đang chạy so sánh. Ở chế độ chỉ C, cùng nút này phục hồi bước B bị lỗi trước khi kiểm chứng. Mỗi lượt có mã mới, giữ lịch sử gọi và cộng cả usage thất bại; lỗi vĩnh viễn không có nút thử lại. Khi model, cấu hình hoặc prompt sinh đổi, cần gửi lại câu hỏi. Các thao tác thử lại trong giao diện được lưu riêng, không cập nhật điểm thực nghiệm đã đóng băng.

Chọn **Lịch sử hỏi đáp** ở thanh bên để tìm và mở lại câu hỏi, kết quả A/B/C và nguyên văn nguồn sau khi tắt ứng dụng. Dữ liệu được đọc từ `.local/application.jsonl`, không gọi Gemini hoặc nạp model embedding. Các lượt mới được nhóm theo lần gửi; câu hỏi giống nhau ở hai lần gửi vẫn tách riêng. Với nhật ký cũ thiếu thông tin nhóm, A và cặp B/C có thể hiển thị thành hai mục.

Ở màn hình trả lời hoặc lịch sử, dùng **Kết quả cần tải** để chọn tất cả hoặc chọn riêng A, B, C khi có nhiều kết quả. Tải **TXT** để lưu văn bản UTF-8 hoặc **Markdown (.md)** để đưa câu trả lời và liên kết trích dẫn theo phiên bản Python vào báo cáo. Thao tác tải dùng dữ liệu có sẵn trong phiên hoặc lịch sử.

Khi một câu hỏi có nhiều lần thử, mở **Các lần đã lưu của câu hỏi này**, chọn một lần rồi dùng **Tải lần đã lưu**. Tệp ghi mã lượt và thời điểm để đối chiếu trước và sau khi thử lại. Bản Markdown của C kèm độ phủ câu hỏi và đánh giá theo từng nhận định nếu nhật ký có lưu kết quả kiểm chứng.

Bật **Đối chiếu hai lần đã lưu** để xem hai kết quả cạnh nhau cùng trạng thái và nguồn. Nút **Tải bản đối chiếu (.md)** lưu đúng hai lần đang xem cùng mã lượt, thời điểm, nguồn và kết quả kiểm chứng của C nếu có. Dùng **Tải danh sách đã lọc (.csv)** để lấy kết quả mới nhất của từng cấu hình trong tất cả lượt hỏi khớp bộ lọc, kể cả những lượt ở trang khác.

Dán mã lượt hoặc nguyên dòng **Mã lượt** từ tệp xuất vào ô tìm kiếm để mở đúng câu hỏi. Nếu mã thuộc một lần thử cũ, lịch sử tự mở và chọn lần đó trong **Các lần đã lưu của câu hỏi này**.

Kết hợp ô tìm kiếm với **Phiên bản Python**, **Trạng thái kết quả** và **Cấu hình trả lời** để thu hẹp danh sách. Khi lọc đồng thời cấu hình C và trạng thái lỗi, kết quả mới nhất của C phải báo lỗi thì lượt hỏi mới khớp. Lịch sử vẫn hiển thị cả nhóm A/B/C của lượt đó để đối chiếu. Chọn 3.10 hoặc 3.11 cũng lấy câu so sánh có phiên bản đó. Dùng **Xóa bộ lọc** để trở về toàn bộ danh sách. Nếu thử lại làm kết quả không còn khớp bộ lọc trạng thái, ứng dụng bỏ bộ lọc trạng thái để hiển thị kết quả mới.

Chọn **Từ ngày** hoặc **Đến ngày** để giới hạn lịch sử. Phạm vi bao gồm cả hai ngày và dựa trên lần lưu mới nhất của mỗi nhóm, theo giờ trên máy.

Lịch sử hiển thị kết quả mới nhất cùng mục **Các lần đã lưu của câu hỏi này** để xem các lần thử trước. Nếu yêu cầu C bị ngắt sau khi lưu bản B có câu trả lời, bạn có thể chọn **Tiếp tục kiểm chứng C** để dùng lại bản B và nguồn đã lấy. Nút **Đưa câu hỏi vào biểu mẫu** khôi phục câu hỏi, phiên bản và chế độ đã gửi. Bạn có thể sửa trước khi nhấn **Tra cứu**. Với nhật ký cũ chỉ còn một bản B, biểu mẫu mở ở chế độ B. Khi đọc, ứng dụng bỏ qua dòng lỗi hoặc ghi dở và tách lượt ghi tiếp theo thành dòng mới. Nhật ký hỏi đáp cá nhân được loại khỏi Git và gói bàn giao.

Toàn bộ lịch sử được chia thành **25 lượt hỏi mỗi trang**, gồm cả các lượt cũ hơn 500 bản ghi. Dùng **Trang trước**, **Trang sau** hoặc nhập số **Trang** để chuyển; nhóm A/B/C cùng các lần thử luôn nằm trong một lượt hỏi. Tìm kiếm và bộ lọc áp dụng trên toàn bộ lịch sử trước khi chia trang. Đổi bộ lọc sẽ trở về trang đầu; thử lại từ trang cũ sẽ tự mở kết quả mới. Hiện nhật ký JSONL được quét và đọc vào bộ nhớ trước khi chia trang; phân trang giới hạn danh sách hiển thị.

Với lỗi dịch vụ tạm thời đủ dữ liệu, lịch sử có nút **Thử lại tạo câu trả lời A/B** hoặc **Thử lại kiểm chứng C**. Thử lại A giữ nguyên B/C; thử lại B tạo C đi kèm từ đúng bản B vừa phục hồi; thử lại C dùng nguyên bản B đã lưu. Nếu B đã được lưu nhưng C bị gián đoạn, dùng **Tiếp tục kiểm chứng C**. Chỉ thao tác nhấn nút mới gọi Gemini. Kết quả mới được lưu thêm, cộng usage của các lần thất bại và tự được chọn để xem; mở trang hoặc tải lại không tự gửi tiếp. Lượt đã có kết quả mới hơn, lỗi vĩnh viễn, dữ liệu thiếu hoặc khác model/cấu hình/prompt sinh không được ghép để thử lại; khi đó hãy đưa câu hỏi vào biểu mẫu để gửi yêu cầu mới.

C chỉ trả bản nháp khi mọi claim được đánh giá `supported`. Claim bị `contradicted` hoặc `insufficient` làm kết quả thành `insufficient_evidence`. API/JSON/schema lỗi luôn là `error`. JSON hợp lệ và nhãn supported không chứng minh đúng tuyệt đối; cần người chấm bằng nguồn gốc.

Chạy `python -m scripts.release.check_llm` để thử một câu phát triển qua A/B/C. Lệnh này giới hạn một attempt cho mỗi bước, tối đa ba request sinh/kiểm chứng; SDK automatic continuation được tắt. Nó lưu `results/experiments/live_smoke.json`, không phải bảng chất lượng trên test độc lập. Có thể dùng `--mode B` để chỉ kiểm tra một lần sinh khi chẩn đoán kết nối. Nếu chỉ verifier bị lỗi tạm thời, `--retry-verification` gửi một request kiểm chứng lại trên đúng bản nháp/nguồn B đã lưu, không sinh lại B; kết quả kiểm chứng trước được giữ trong `previous_verification_records` và trace. Không dùng việc thử lại có chọn lọc này trong phép đo test đã đóng băng.

Giao diện chỉ cache model/chỉ mục, khóa cache gồm cấu hình và mã băm dữ liệu. Không cache câu trả lời, tránh lẫn câu hỏi, phiên bản hoặc chế độ. `.local/application.jsonl` lưu trạng thái, bản nháp, bằng chứng, prompt, verdict, model trả về, thời gian và usage. Không chia sẻ log nếu câu hỏi có thông tin riêng.

## 7 Chuẩn bị dữ liệu đánh giá

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate validate
```

Bộ gốc đã có 12 câu dev và 24 câu test được duyệt. Khi bổ sung câu mới, mở nguồn, xác nhận `gold_claims`, điền `acceptable_evidence_sets` bằng ID thật từ corpus. Mỗi danh sách con là **một bộ bằng chứng đủ cho toàn bộ đáp án**; nhiều danh sách con là những bộ thay thế. Với câu không trả lời, ghi `rationale` và hành động mong đợi. Điền thông tin người/ngày rà soát thật; lưu đề xuất mới riêng trước khi duyệt.

Với bộ riêng, chạy `python -m scripts.evaluate validate --split test --questions <tep-cau-hoi.jsonl>` để kiểm tra ID nguồn, phiên bản, trùng lặp với dev và xem các ID còn chờ duyệt. Thêm `--require-review` để yêu cầu đủ thông tin duyệt trước khi đóng băng.

Để tạo phiếu có đoạn nguồn trích sẵn và nhập quyết định của người duyệt vào một bản đề riêng, chạy các lệnh sau với hai thư mục đầu ra mới.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.audit.gold_review prepare --split test --questions data/benchmarks/vietnamese_holdout_20261202/questions.jsonl --out results/audits/reviews/vi_holdout
# Người duyệt đọc REVIEW.md và điền question_reviews.jsonl.
.\.venv\Scripts\python.exe -X utf8 -m scripts.audit.gold_review apply --split test --questions data/benchmarks/vietnamese_holdout_20261202/questions.jsonl --reviews results/audits/reviews/vi_holdout/question_reviews.jsonl --out results/audits/reviews/vi_holdout_approved
```

Lệnh `apply` kiểm tra tên, ngày, quyết định duyệt và mã đối chiếu nguồn của từng phiếu. Khi tất cả đã chọn `approve`, dùng `questions.jsonl` trong thư mục đầu ra với `freeze --questions`. Nếu cần sửa đáp án hay nguồn, cập nhật bản đề riêng rồi tạo phiếu mới để người duyệt thấy đúng phiên bản.

Các tệp gợi ý `data/benchmarks/dev_evidence_candidates.jsonl` và `data/corpus/history_review_draft.json` trước đây dùng corpus ba trang, với 67 ghi chú chờ rà soát. Chúng không được tự động đưa vào gold hoặc history_note. Với corpus mới, tạo lại bằng `scripts.build.prepare_dev_review --out <file_mới>` và `scripts.audit.review_history --out <file_mới>`.

Tạo test từ các nhóm API/sự kiện chưa dùng điều chỉnh. Mọi câu diễn đạt lại, câu phiên bản cũ/mới của cùng sự kiện nằm cùng `group_id` và cùng split. Kiểm tra tự động bắt nhóm trùng và câu trùng nguyên văn; vẫn cần người rà soát các cách diễn đạt gần nghĩa. Không đưa gold vào corpus/prompt.

Kho đầy đủ hiện đã được dựng theo quy trình archive ở mục 4. `data/sources/sources_full.json` liệt kê 933 nguồn hiện tại. Chọn các nhóm API chưa dùng điều chỉnh để xây bộ câu hỏi mới; số trang đã tải không phải độ chính xác trả lời. Rà lại các ID bằng chứng sau mỗi lần dựng corpus.

## 8 Đóng băng chạy và chấm thủ công

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate freeze --split test --out results/experiments/frozen/test_v1 --repeats 1 --seed 2026
.\.venv\Scripts\python.exe -m scripts.evaluate run --frozen results/experiments/frozen/test_v1
.\.venv\Scripts\python.exe -m scripts.evaluate review-template --runs results/experiments/frozen/test_v1/runs.jsonl --questions results/experiments/frozen/test_v1/questions.jsonl --out results/experiments/frozen/test_v1/reviews.jsonl
```

Để diễn tập trên dev, dùng `--split dev --out results/experiments/frozen/dev_v1` để tập quy trình. Freeze từ chối tập rỗng, câu chưa được người rà soát hoặc gold thiếu bằng chứng. Nó băm mã nguồn, dữ liệu gốc, câu hỏi, cấu hình, prompt, chỉ mục và ghi phiên bản thư viện/model. Chạy sẽ từ chối nếu những thành phần này thay đổi. Mỗi snapshot chỉ bắt đầu một lần; nếu bị ngắt, giữ log, công bố lần chạy chưa hoàn tất và tạo snapshot/lần chạy mới, không âm thầm ghi đè.

Với bộ câu hỏi riêng đã được người duyệt xác nhận, thêm `--questions <tep-da-duyet.jsonl>` khi chạy `freeze`. Tệp phải đúng `--split` và được đối chiếu với split đối diện trong `data/`. Snapshot giữ nguyên từng byte của tệp trong `questions.jsonl`, ghi tên tệp gốc và SHA-256 trong `freeze.json`. Dùng bản sao trong snapshot cho bước chạy và chấm.

### Chấm điểm thủ công

Thêm `--blind` vào `review-template` để ẩn nhãn A/B/C và xáo thứ tự phiếu. Gửi phiếu cho người chấm và giữ log gốc để ghép lại bằng `run_id` khi tổng hợp.

Mở `reviews.jsonl`, đọc câu hỏi, gold và đúng đoạn nguồn mà từng nhận định dẫn. Dùng phán đoán của người chấm dựa trên nguồn gốc. Với lượt trả lời, điền các trường sau.

| Trường | Cách chấm |
|---|---|
| `answer_correct` | Đúng khi đủ ý gold, đúng phiên bản và điều kiện, mọi nhận định thêm đều đúng. |
| `version_error` | Đúng nếu có ít nhất một nhận định gán sai phiên bản. |
| `citation_links_correct` | Đếm các cặp nhận định và ID nguồn thực sự chứng minh nội dung và phiên bản. |
| `claims_supported` | Đếm các nhận định có đủ căn cứ từ nguồn hợp lệ. |
| `retrieval_sufficient` | Để `null` nếu đối chiếu theo bộ nguồn gold. Khi xác nhận bộ nguồn đủ hoặc thiếu khác với gold, ghi lý do trong `notes`. |

Giữ nguyên `citation_links_total` và `claims_total` do script điền. Với lượt từ chối hay lỗi, để trống các trường chất lượng và giữ trạng thái đã ghi. Đối chiếu ghi chú lịch sử theo chủ thể, sự kiện và `history_targets`. Điền `reviewer`, `reviewed_at` và đặt `review_status=human_reviewed` sau khi chấm. Độ chính xác trên gold có đáp án dùng tất cả lượt gold có đáp án làm mẫu số. Độ đúng khi đã trả lời dùng các lượt có `status=answer`. Độ bao phủ dùng số lượt có `status=answer` trên tập đang xét.

Tổng hợp phiếu chấm bằng lệnh sau.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate summarize --runs results/experiments/frozen/test_v1/runs.jsonl --questions results/experiments/frozen/test_v1/questions.jsonl --reviews results/experiments/frozen/test_v1/reviews.jsonl --out results/experiments/frozen/test_v1/metrics.json
```

Kết quả gồm JSON theo toàn tập/từng group và bảng Markdown. Nếu mẫu số 0 hoặc chưa chấm đủ, giá trị là `null`/`N/A`, không tự gán 0 hay 100%. Lỗi dịch vụ vẫn ở mẫu số đầu cuối; báo tỷ lệ lỗi riêng. C có chi phí B cộng kiểm chứng dù thí nghiệm tái sử dụng B để tiết kiệm lượt gọi. Nếu usage của yêu cầu lỗi không biết, `usage_complete=false`; số token ghi được là phần quan sát, không coi đó là hóa đơn đầy đủ.

Bảng Markdown đếm C chặn đúng khi người chấm xác định B sai và C từ chối vì thiếu bằng chứng. C chặn nhầm khi người chấm xác định B đúng và C từ chối vì thiếu bằng chứng. Lượt C gặp lỗi và lượt B chưa chấm có số đếm riêng.

Khi chỉ thay bộ kiểm chứng, dùng `python -m scripts.evaluate.recheck_verifier --frozen <thu_muc_snapshot> --out <thu_muc_moi>`. Lệnh chạy C trên từng bản B của snapshot. Chỉ các bản B có câu trả lời mới cần gọi Gemini. Thư mục kết quả chứa `trace.jsonl` và `summary.json` với quyết định của C trước và sau, mã bản nháp và số lần gọi thêm.

Để thử lại những bản B đã trả lời nhưng bước C gặp lỗi LLM, thêm `--retry-errors-from <thu_muc_kiem_chung_day_du>` và chọn một thư mục mới cho `--out`. Mỗi kết quả thử lại dẫn về mã lượt C đã gặp lỗi.

Để chạy lại **cả hai verifier** trên cùng bản B, dùng `scripts.evaluate.compare_verifiers`. Lệnh dùng chung pipeline, cấu hình B và model Gemini đang cấu hình. Quy tắc, prompt và schema của verifier cũ lấy từ mốc Git cục bộ đáng tin cậy. Verifier mới lấy từ mã đang làm việc. Ví dụ dưới đây dùng snapshot đã lưu ngày 24/11, có thể lấy bằng cách giải nén `results/experiments/test24_gemini_scored_20261124.zip` vào thư mục snapshot nếu chưa có.

```powershell
$snapshot = "results/experiments/frozen/test24_20261124"
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_verifiers --frozen $snapshot --baseline-ref 10d05d6 --reviews "$snapshot/review_final.jsonl" --out results/experiments/runs/compare_preview
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_verifiers --frozen $snapshot --baseline-ref 10d05d6 --reviews "$snapshot/review_final.jsonl" --out results/experiments/runs/compare_live --question-id test05 --live
```

Mặc định chỉ tạo `plan.json` với mã băm dữ liệu và phiên bản verifier. `--live` gọi Gemini và tạo `baseline.jsonl`, `candidate.jsonl`, `summary.json` và bảng `summary.md`. Bỏ `--question-id` để chạy cả snapshot. Phiếu chấm B là tùy chọn. Khi có phiếu đã duyệt, báo cáo tính tỷ lệ chặn B sai, tỷ lệ từ chối B đúng và độ đủ nguồn của các bản nháp được công bố. Báo cáo giữ lỗi API trong nhóm lỗi và đếm token cùng số lần gọi ở bước C.

Bộ [12 ca kiểm chứng đã khóa](data/benchmarks/verifier_cases_20261130.json) gồm 4 cặp cùng câu hỏi và nguồn, mỗi cặp có một bản đúng hai vế và một bản sai một vế. Bốn ca còn lại kiểm tra điều kiện hoặc phủ định, gồm hai bản dự kiến được chấp nhận và hai bản dự kiến bị từ chối. Mỗi ca lưu nguyên đoạn nguồn và lý do đặt kỳ vọng. Đây là các bản B viết tay với nhãn đối chứng từ tài liệu đã lưu, đang chờ chấm độc lập.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_verifiers --cases data/benchmarks/verifier_cases_20261130.json --baseline-ref 10d05d6 --out results/experiments/runs/verifier_cases_preview
```

Chọn một thư mục đầu ra mới và thêm `--live` để chạy đủ hai verifier trên 12 ca. Báo cáo đối chiếu quyết định với kỳ vọng trong mục `control_outcomes`. Lượt chạy có tối đa 24 bước C trước retry ở tầng gọi API.

Bộ [7 ca hồi quy lịch sử](data/benchmarks/verifier_regression_cases_20261130.json) dùng đúng các bản B và đoạn nguồn trong log ngày 27/11. Bộ gồm bốn ca C giữ nội dung sai hoặc thiếu ý, một ca C từ chối bản B đúng và hai ca C giữ bản B dù trích dẫn bị thiếu đoạn nối. Nhãn kỳ vọng dựa trên phiếu rà soát Codex theo nguồn ngày 28/11. Kết quả C đã lưu có mã lượt và mã prompt riêng. `--baseline-ref` chọn mốc mã dùng để chạy lại phép so sánh hiện tại.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_verifiers --cases data/benchmarks/verifier_regression_cases_20261130.json --baseline-ref 10d05d6 --out results/experiments/runs/verifier_regressions_preview
```

Khi chạy với `--live`, bộ hồi quy này có tối đa 14 bước C trước retry.

Để đo riêng ảnh hưởng của prompt sinh B, dùng `scripts.evaluate.compare_generation` với [hai ca fromisoformat đã khóa nguồn](data/benchmarks/generation_scope_cases_20261201.json). Công cụ dùng cùng câu hỏi, thứ tự nguồn, schema, cấu hình và model cho hai prompt. Kết quả ghi có kết luận chung hay không, kết luận có dẫn đoạn định nghĩa không, và bản B có nêu ngoại lệ dựa trên cùng định nghĩa và phiên bản hay không. Đây là các dấu hiệu tự động để đọc lại bản B theo từng ca.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_generation --cases data/benchmarks/generation_scope_cases_20261201.json --baseline-ref 10d05d6 --out results/experiments/runs/generation_scope_preview
```

Chọn thư mục đầu ra mới và thêm `--live` để chạy Gemini. Bộ này có hai ca và tối đa bốn bước B trước retry. Mỗi prompt có một trace JSONL, và `summary.json` tổng hợp kết quả, lỗi API và token.

## Tệp nghiên cứu cục bộ

Git bỏ qua đầu ra mới trong `results/` theo mặc định. Chỉ thêm ngoại lệ cụ thể trong [.gitignore](.gitignore) cho kết quả công bố hoặc dữ liệu mà demo và công cụ tái lập cần đọc. Lưu bản nháp mới trong `docs/` và dữ liệu làm việc mới trong `data/local/`.

## 9 Đóng gói và khởi động bản giải nén

Bản đã kiểm tra là `rag_phien_ban_final_20261125.zip`, gồm 150 tệp, dung lượng 416,24 MiB, SHA256 `336a27831e60959dea5c6becc57b04118c5904bad20b6887a5a1df665e2a9067`. Gói này lưu trạng thái ngày 25/11; tài liệu và biên bản cài mới ngày 26/11 nằm trong repo hiện tại.

Để tạo gói mới kèm model embedding đã cố định, chạy lệnh dưới đây từ thư mục dự án. Chọn tên chưa tồn tại; công cụ từ chối ghi đè gói cũ.

```powershell
.\.venv\Scripts\python.exe -m scripts.release.package_project --include-embedding-model --out ..\rag_phien_ban_updated.zip
```

Gói kèm mã nguồn, corpus, chỉ mục, các trang ứng dụng và snapshot embedding đang dùng. Khi giải nén, giữ nguyên thư mục `.cache` bên trong dự án để tra cứu nguồn offline. Máy mới cần cài Python 3.11 trở lên và cài thư viện theo mục 1 hoặc `setup.ps1`, sau đó mở `run_app.cmd`.

Trang kết quả đã lưu, Nhật ký demo, Kiểm tra tương thích và Tra cứu nguồn dùng được khi cài xong thư viện. Để hỏi đáp qua Gemini, tạo `.env` từ `.env.example` rồi điền khóa và model trên máy sử dụng.

## Cấu trúc mã nguồn

| File | Trách nhiệm |
|---|---|
| `src/retrieval/collect.py` | Tải và xác minh HTML, manifest |
| `scripts/build/expand_corpus.py`, `scripts/audit/check_expanded_corpus.py` | Nhập archive chính thức, dựng snapshot, kiểm tra và kích hoạt corpus đầy đủ |
| `src/retrieval/chunk.py` | Trích nội dung, chia đoạn, tạo ứng viên history_note |
| `src/retrieval/embedding.py`, `src/retrieval/retrieve.py` | Tokenizer, vector, chỉ mục, xếp hạng |
| `src/core/version_policy.py` | Chuẩn hóa yêu cầu và điều kiện hợp lệ nguồn |
| `src/generation/llm_client.py` | Gemini, timeout, retry giới hạn, usage |
| `src/generation/generate.py` | Prompt chung A/B, schema claim, dựng câu trả lời |
| `src/verification/verify.py` | Kiểm tra quy tắc và schema verdict ngữ nghĩa |
| `src/core/pipeline.py` | Điều phối A/B/C, tái sử dụng B, log |
| `src/core/evaluation.py`, `scripts/evaluate/cli.py` | Đóng băng, chạy cặp, phiếu chấm, chỉ số |
| `app.py` | Giao diện tiếng Việt |
| `src/core/history.py`, `src/ui/history_ui.py` | Đọc nhật ký, nhóm lượt hỏi, tìm kiếm và mở lại kết quả đã lưu |
| `src/ui/history_actions.py` | Kiểm tra bản ghi và thực hiện thử lại lỗi từ lịch sử trên đúng dữ liệu đã lưu |
| `tests/` | Kiểm thử logic với dữ liệu giả lập |
| `data/` | Danh mục nguồn, bộ câu hỏi và dữ liệu đối chứng |
| `results/` | Bảng điểm và dữ liệu dùng cho demo, đánh giá, tái lập |
| `results/audits/answer_audits/` | Rà soát từng đáp án A/B/C, nguồn đã dẫn và bảng lỗi |

## Nguồn đối chiếu kỹ thuật

Đã đọc tài liệu chính thức ngày 20–21/10/2026, kiểm tra cấu hình với SDK Google GenAI 2.32.0 và chạy thành công luồng A/B/C bằng API thật trên một câu phát triển.

- [Google GenAI SDK](https://googleapis.github.io/python-genai/): `models.generate_content`, `response_json_schema`, client và response. Dự án chọn API có tài liệu này; không sao chép máy móc ví dụ `interactions` trong bản hướng dẫn Word.
- [Google structured outputs](https://ai.google.dev/gemini-api/docs/structured-output): schema không thay thế việc kiểm tra nội dung.
- [Sentence Transformers](https://www.sbert.net/examples/sentence_transformer/applications/computing-embeddings/README.html): embedding và giới hạn `max_seq_length`.
- [tomllib 3.11](https://docs.python.org/3.11/library/tomllib.html), [asyncio 3.10](https://docs.python.org/3.10/library/asyncio-task.html), [asyncio 3.11](https://docs.python.org/3.11/library/asyncio-task.html): nguồn bản nhỏ.

Nếu thay SDK, model, tokenizer hoặc cách chia đoạn, kiểm tra lại rồi đóng băng thí nghiệm mới. Không sửa từ lỗi test rồi tiếp tục gọi kết quả cũ là kiểm thử độc lập.
