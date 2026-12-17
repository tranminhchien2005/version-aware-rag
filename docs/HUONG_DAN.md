# Hướng dẫn kỹ thuật

[Trang chính](../README.md) · [Trạng thái dự án](PROJECT_STATUS.md)

Chạy các lệnh từ thư mục gốc. Chọn phần phù hợp với mục tiêu của bạn.

- [Cài môi trường](#1-cài-môi-trường-trên-windows) và [mở demo](#mở-demo-bảo-vệ)
- [Dựng dữ liệu](#3-thu-thập-bản-nhỏ-hoặc-dùng-corpus-đầy-đủ) và [lập chỉ mục](#5-lập-chỉ-mục-và-kiểm-tra-tìm-kiếm)
- [Chấm điểm](#chấm-điểm-thủ-công) và [đóng gói](#9-đóng-gói-và-khởi-động-bản-giải-nén)

## 1 Cài môi trường trên Windows

Các lệnh dưới đây dùng **PowerShell**, chạy từ thư mục dự án. Cài Python 3.11 trở lên từ [python.org](https://www.python.org/downloads/windows/) nếu chưa có. Python chạy ứng dụng và hai phiên bản tài liệu được nghiên cứu là hai việc khác nhau.

Nếu đã chạy `setup.ps1`, chuyển đến phần kiểm thử. Để cài thủ công, mở PowerShell tại thư mục chứa `app.py` và dùng các lệnh dưới đây.

```powershell
# Bắt đầu tại thư mục chứa app.py
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe -m pip check
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

Dùng đường dẫn `.venv\Scripts\python.exe` trực tiếp nên không cần đổi ExecutionPolicy hoặc kích hoạt môi trường. `setup.ps1` tự động hóa việc cài nếu máy cho phép chạy PowerShell script; các lệnh trực tiếp ở trên là đủ. `requirements.txt` chứa khoảng phiên bản; `requirements.lock.txt` là danh sách phiên bản thực tế đã cài và kiểm tra. Các phiên bản chính: Sentence Transformers 5.7.0, Google GenAI 2.32.0, Streamlit 1.66.0, NumPy 2.4.6 và BeautifulSoup 4.15.0.

Ngày 26/11/2026 đã kiểm tra cài mới trên Windows, Python 3.11.17: tạo venv sạch và tải thư viện bằng `pip install --no-cache-dir -r requirements.lock.txt`. Đủ 85/85 phiên bản khớp khóa, `pip check` đạt, 136/136 kiểm thử đạt. Bản ZIP bàn giao giải nén lại chạy được 7 luồng giao diện qua AppTest, tra cứu offline bằng model trong gói và khởi động Streamlit trả HTTP 200. Lượt này dùng môi trường mới trên cùng máy Windows; kiểm tra bằng các lệnh trực tiếp, chưa chạy `setup.ps1`. [Biên bản cài mới](../results/audits/clean_install_20261126.json)

Mở `.env` bằng trình soạn thảo trên máy. Điền `GEMINI_API_KEY` và `LLM_MODEL` có thật, được tài khoản hỗ trợ. Không gửi khóa trong chat, không đưa vào Git hoặc ảnh chụp. Lấy khóa tại [Google AI Studio](https://aistudio.google.com/apikey). Dự án không tự chọn một model ID có thể đã hết hỗ trợ. Có thể dùng biến môi trường PowerShell thay `.env`; biến môi trường có ưu tiên cao hơn.

```powershell
.\.venv\Scripts\python.exe -m scripts.release.check_environment
```

`check_environment` chỉ cho biết khóa đã được cấu hình hay chưa, không hiển thị giá trị. Lần chạy embedding đầu cần tải model; máy không cần GPU cho bộ nhỏ. Không đặt `temperature=0` mặc định; chỉ sửa `llm_temperature` khi model đã chọn hỗ trợ.

Để kiểm tra tên model bằng khóa đã cấu hình, dùng `python -m scripts.release.list_models`. Model ở lượt chạy thành công mới nhất là `gemini-3.5-flash-lite`. Nếu gặp 404, kiểm tra model và thông báo nhà cung cấp; nếu gặp 403, xử lý quyền project với Google; nếu gặp 503, đó là thông báo quá tải dịch vụ. Không tự động thử nhiều model khi bị từ chối quyền. Khi đổi model giữa các lần thử, chạy mới A/B/C để giữ cùng model, không dùng lại bản nháp B tạo bởi model khác.

`LLM_MIN_INTERVAL_SECONDS` mặc định là 5 giây, giãn thời điểm bắt đầu các yêu cầu Gemini. Các client dùng cùng khóa và model trong một tiến trình chia sẻ lịch gọi này, gồm bước sinh, kiểm chứng và các lần thử lại. Bạn có thể đặt 0..60 giây trong `.env` theo hạn mức tài khoản. Khi chạy nhiều tiến trình, mỗi tiến trình có lịch riêng.

Khi gặp lỗi 500/502/503/504, chương trình chờ tối thiểu 10, 20 rồi 40 giây trước các lần thử lại, cộng một khoảng ngẫu nhiên 0..1 giây. Riêng lỗi 503, sau khi tính cả thời gian chờ dịch vụ yêu cầu, chương trình cộng thêm ngẫu nhiên từ 0 đến 25% thời gian chờ (tối đa 10 giây) thay cho khoảng 0..1 giây. Với 429, chương trình dùng gợi ý chờ từ dịch vụ; khi thiếu gợi ý, thời gian chờ là 60 giây. Lịch chung cũng ghi nhận thời gian chờ sau lỗi cuối cùng để yêu cầu kế tiếp chờ đủ. `LLM_MAX_ATTEMPTS` mặc định là 4 và cho phép 1..4 (giữ giới hạn đã đặt trong .env hoặc Secrets). Mỗi lần gọi thực tế được đếm trong usage; usage của lượt thất bại chưa biết được ghi `usage_complete=false`.

`LLM_TOTAL_TIMEOUT_SECONDS` mặc định là 180 giây cho mỗi bước sinh hoặc kiểm chứng, gồm cả thời gian chờ lịch gọi và các lần thử lại. Timeout của từng lần gọi được giảm theo ngân sách còn lại. Khi dịch vụ yêu cầu chờ lâu hơn ngân sách, ứng dụng trả lỗi và cho phép người dùng thử lại sau.

## 2 Kiểm thử trước khi tải dữ liệu

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m scripts.audit.test_project
.\.venv\Scripts\python.exe -m scripts.release.demo_offline
```

`scripts.audit.test_project` chạy cùng bộ kiểm thử và lưu kết quả vào `results/audits/software_tests.json`, `results/audits/test-output.txt`. Demo offline dùng test double cho vector và LLM để xác nhận A/B/C nối được với nhau. Nó không trả lời câu hỏi Python thật. Các kiểm thử không gọi API trả phí.

Trên pull request, job **Offline software tests** chạy `unittest discover` bằng Python 3.11 và cài các thư viện cần cho kiểm thử theo `requirements.lock.txt`. Ba ca tích hợp cần đủ trình thông dịch Python 3.10, 3.11 và 3.12 chạy riêng trong job quét tương thích. [Workflow](../.github/workflows/compatibility.yml)

Có thể kiểm tra nhánh hỏi lại bằng CLI mà chưa cần model/API/corpus:

```powershell
.\.venv\Scripts\python.exe -m scripts.release.ask 'Hướng dẫn dùng asyncio.TaskGroup' --compare
```

Kết quả mong đợi: A/B/C đều `clarify`, không gọi LLM. Nếu thiếu `.venv`, Python 3.8 hiện có chạy được các kiểm thử lõi dùng thư viện đã có; không dùng Python 3.8 để cài/chạy ứng dụng đầy đủ.

## Mở demo bảo vệ

Bản Streamlit Community Cloud tải chỉ mục 933 trang từ GitHub Releases khi có lượt tra cứu đầu tiên. Ứng dụng kiểm tra SHA-256 trong `cloud_corpus.json`, lưu chỉ mục vào cache và tải đúng phiên bản mô hình embedding ghi trong `config.json`. Chủ app điền `GEMINI_API_KEY` và `LLM_MODEL` ở cấp gốc trong **Settings → Secrets** để bật sinh câu trả lời. Chế độ **Tra cứu nguồn** chỉ cần chỉ mục và mô hình embedding. Đặt `RAG_CLOUD_CORPUS="1"` để bật cách tải này trên đường dẫn triển khai tùy chọn. Lịch sử hỏi đáp trên bản công khai chỉ tồn tại trong phiên của người dùng.

Chạy `run_app.cmd` rồi mở Local URL trong trình duyệt. Trong nhóm **Nghiên cứu và đánh giá** ở thanh bên, chọn **Kết quả thực nghiệm**. Hai thẻ đầu hiển thị điểm A/B/C trên P1.4 và P0. Hãy so sánh các cấu hình trong cùng một thẻ vì hai bộ câu hỏi khác nhau.

Chọn **Phát lại từng câu · 24/11** để xem 24 câu đã chấm. Trang mở sẵn test05. Chọn **Đáp án đã duyệt**, rồi mở **Mã lượt và bằng chứng** dưới B và C để giải thích câu so sánh thiếu Python 3.10. Có thể chọn test07 để minh họa lỗi dịch vụ. Trang này đọc kết quả đã lưu trên máy.

### Hai câu hỏi để thử giới hạn bằng chứng

Trong **Hỏi đáp tài liệu**, chọn cấu hình B và tắt chế độ so sánh cấu hình.

- **Python 3.11** — «Trong Python 3.11, math.sqrt(9) có trả về 81 không?» Kết quả là `3.0`. Khi có định nghĩa đúng phiên bản, bộ tính ví dụ có thể bổ sung kết quả nếu mô hình báo thiếu bằng chứng. Quy tắc này chỉ áp dụng cho số chính phương nguyên không âm dưới `10**15`.
- **Python 3.10** — «Trong Python 3.10, math.cbrt dùng như thế nào?» Nếu B báo thiếu bằng chứng, giao diện tra thêm ghi chú giới thiệu API ở Python 3.11. Ghi chú có liên kết nguồn riêng và nằm ngoài bản ghi B xuất ra. Chọn 3.11 để hỏi cách dùng.

Hai ca này được bổ sung sau các lần đo P0 và P1.4. Điểm trong báo cáo vẫn thuộc về phiên bản đã đo.

## Thử Python 3.12 trong luồng chính

Trên máy cục bộ, vào **Tra cứu nguồn** hoặc **Hỏi đáp tài liệu** rồi bật **Thử kho Python 3.10 – 3.12**. Chọn một phiên bản hoặc một cặp để đối chiếu. [Kho thư viện chuẩn](../data/corpus/p13_stdlib/README.md) có 950 trang và 91.280 đoạn. Thử tìm `random.binomialvariate` ở 3.12 hoặc so sánh `pathlib.Path.glob` giữa 3.11 và 3.12.

Bật **Dùng kho rút gọn 6 mô đun** để quay lại [bản thử 17 trang](../data/corpus/p13_312/README.md). Nếu máy chỉ có bản rút gọn, giao diện hiển thị tên sáu mô đun ngay khi bật thử. Tắt **Thử kho Python 3.10 – 3.12** để dùng kho gốc 3.10 và 3.11.

## Chọn cách tìm tài liệu Python 3.10 và 3.11

Trong **Hỏi đáp tài liệu** hoặc **Tra cứu nguồn**, chọn **Tìm kiếm** rồi nhấn **Tra cứu**. Lựa chọn này độc lập với cách trả lời A, B hoặc C.

- **Tiêu chuẩn** dùng cấu hình mặc định của dự án (`vi_technical_v2`).
- **Nâng cao (thử nghiệm)** dùng `vi_api_sparse_v1` để tìm API qua mô tả tiếng Việt, kể cả câu không dấu. Chế độ này có thể chậm hơn và bỏ sót bằng chứng. Xem [kết quả trên câu mới](../data/benchmarks/p1_sparse_transfer_20261215/README.md).

Để thử mà không gọi Gemini, vào **Tra cứu nguồn**, chọn Python 3.10 và nhập `Ham nao kiem tra mot duong dan co phai lien ket tuong trung khong?`. So sánh các đoạn nguồn của hai chế độ. Khi nhập chính xác tên API, ứng dụng ưu tiên tra cứu trực tiếp. Trong lịch sử hỏi đáp, nút **Đưa câu hỏi vào biểu mẫu** khôi phục chế độ đã dùng nếu máy có đủ mô hình.

Nếu chưa có ViT5, ứng dụng vẫn chạy Tiêu chuẩn. Để tải mô hình trên máy cục bộ, chạy `.venv\Scripts\python.exe -m src.retrieval.vi_accents` từ thư mục dự án có kết nối mạng rồi tải lại trang. Lần tra cứu đầu tiên có thể mất thêm thời gian nạp mô hình. Thao tác đổi chế độ không sửa `config.json`.

## Đối chiếu từng ý

Trong **Hỏi đáp tài liệu** và **Lịch sử hỏi đáp**, mở từng ý để kiểm tra phiên bản, đoạn gốc và liên kết nguồn. Chọn **C — Lọc và kiểm chứng** để xem lý do C chấp nhận hoặc từ chối. [Phạm vi quy tắc và 24 ca thử ngoại tuyến](../data/benchmarks/p12_claims_20261215/README.md).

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

Để đo riêng một lượt, chọn chế độ bằng `--query-expansion` trong lệnh dưới đây. [Bộ phát triển 14 câu](../data/benchmarks/vietnamese_hybrid_dev_20261202/questions.jsonl) · [Phiếu nguồn của bộ 24 câu](../data/benchmarks/vietnamese_holdout_20261202/REVIEW.md)

Với câu hỏi tiếng Việt đối chiếu hai thao tác, dùng `vi_section_compare_v1` trong cấu hình hoặc ở CLI. Chế độ này tìm mục API cho từng vế bằng dấu hiệu mô tả và thứ hạng truy xuất của riêng vế đó. Khi hai vế dẫn đến hai mục khác nhau, mỗi mục được ưu tiên một đoạn trong ngân sách ngữ cảnh hiện có. [Bộ 6 câu đối chiếu](../data/benchmarks/vietnamese_section_comparisons/questions.jsonl)

Chế độ thử nghiệm `vi_definition_compare_v1` còn đối chiếu các cụm từ tiếng Anh của từng vế với phần mô tả ở đầu các mục API. Cụm xuất hiện ở ít định nghĩa có trọng số cao hơn. Để đối chiếu hai chế độ trên các cặp API khác, chạy lệnh đánh giá với `--questions data/benchmarks/vietnamese_definition_comparisons/questions.jsonl` và lần lượt chọn mỗi chế độ bằng `--query-expansion`.

Chọn `vi_definition_compare_v2` để tính thêm điểm khi câu mở đầu của định nghĩa mô tả đúng thao tác. Bản này nhận diện các vế về căn bậc hai và căn lề theo độ rộng, đồng thời xét kiểu dữ liệu như số thực, chuỗi hoặc byte.

Với các cặp đổi radian–độ, sin–arcsin, hàm mũ–logarit tự nhiên, tách tên cuối–thư mục của đường dẫn và mã hóa–giải mã văn bản, chế độ này dùng mô tả của cả hai vế để ưu tiên hai mục API theo thứ tự hỏi.

Với câu hỏi mô tả một thao tác, chế độ này cũng tìm trong mục API khi các dấu hiệu về đối tượng và hành vi cùng xác định được một mục. Ví dụ, “xoay hàng đợi hai đầu” dẫn đến `collections.deque.rotate`. Khi hỏi về số cột thừa hoặc thiếu của bản ghi CSV, hoặc về thư mục đích đã tồn tại khi sao chép cây thư mục, bộ truy xuất ưu tiên đoạn mô tả điều kiện và đoạn nối tiếp trong cùng nguồn.

Ở cấu hình mặc định `vi_technical_v2`, câu so sánh bỏ nguyên tiền tố hoặc hậu tố với bỏ ký tự theo tập ở cùng một đầu sẽ ưu tiên hai mục API tương ứng cho `str` hoặc `bytes`. B lọc nguồn theo các phiên bản được hỏi. Trên bộ phát triển 10 câu, lượt đo offline đủ bộ ID nguồn đề xuất ở A tăng từ 0/10 lên 4/10 và ở B từ 0/10 lên 10/10. [Bộ phát triển](../data/benchmarks/vietnamese_affix_dev_20261211/questions.jsonl)

Để đo thứ tự nguồn theo từng vế, chạy `scripts.evaluate retrieval` với `--split test --questions data/benchmarks/vietnamese_clause_order/questions.jsonl --allow-draft --query-expansion vi_definition_compare_v2`. Mỗi câu có hai ID trong `ordered_evidence_ids`, tương ứng với hai ý trong `gold_claims`. Báo cáo ghi vị trí của từng ID trong ngữ cảnh thực nhận. Chỉ số `ordered` đếm câu có đủ hai nguồn theo đúng thứ tự tương đối. `top_two` đếm phần trong số đó có nguồn ở đúng vị trí 1 và 2. `reversed` đếm câu đảo thứ tự và `incomplete` đếm câu thiếu ít nhất một nguồn. Các câu chưa gắn nhãn thứ tự vẫn được chấm độ phủ như trước.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.evaluate retrieval --split test --questions data/benchmarks/vietnamese_holdout_20261202/questions.jsonl --allow-draft --query-expansion vi_hybrid_v1 --out results/experiments/runs/vi_hybrid_recheck.json
```

### Dịch truy vấn tùy chọn

Chế độ `vi_translate_v1` dành cho thí nghiệm truy xuất. Sau khi cài môi trường, kích hoạt môi trường ảo và chạy hai lệnh sau. Lệnh thứ hai tải mô hình dịch vào bộ nhớ đệm trên máy, cần kết nối mạng ở lần đầu.

```powershell
python -m pip install -r requirements.translation.txt
python -m src.retrieval.vi_translation
```

## 3 Thu thập bản nhỏ hoặc dùng corpus đầy đủ

Bản ZIP kèm chỉ mục có thể chạy ngay sau khi cài thư viện. Với bản clone, xem [cách tải chỉ mục cho ứng dụng](../README.md#chạy-trên-windows). Chỉ chạy các bước dựng kho khi cần thay đổi dữ liệu.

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

Bộ [12 ca kiểm chứng đã khóa](../data/benchmarks/verifier_cases_20261130.json) gồm 4 cặp cùng câu hỏi và nguồn, mỗi cặp có một bản đúng hai vế và một bản sai một vế. Bốn ca còn lại kiểm tra điều kiện hoặc phủ định, gồm hai bản dự kiến được chấp nhận và hai bản dự kiến bị từ chối. Mỗi ca lưu nguyên đoạn nguồn và lý do đặt kỳ vọng. Đây là các bản B viết tay với nhãn đối chứng từ tài liệu đã lưu, đang chờ chấm độc lập.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_verifiers --cases data/benchmarks/verifier_cases_20261130.json --baseline-ref 10d05d6 --out results/experiments/runs/verifier_cases_preview
```

Chọn một thư mục đầu ra mới và thêm `--live` để chạy đủ hai verifier trên 12 ca. Báo cáo đối chiếu quyết định với kỳ vọng trong mục `control_outcomes`. Lượt chạy có tối đa 24 bước C trước retry ở tầng gọi API.

Bộ [7 ca hồi quy lịch sử](../data/benchmarks/verifier_regression_cases_20261130.json) dùng đúng các bản B và đoạn nguồn trong log ngày 27/11. Bộ gồm bốn ca C giữ nội dung sai hoặc thiếu ý, một ca C từ chối bản B đúng và hai ca C giữ bản B dù trích dẫn bị thiếu đoạn nối. Nhãn kỳ vọng dựa trên phiếu rà soát Codex theo nguồn ngày 28/11. Kết quả C đã lưu có mã lượt và mã prompt riêng. `--baseline-ref` chọn mốc mã dùng để chạy lại phép so sánh hiện tại.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_verifiers --cases data/benchmarks/verifier_regression_cases_20261130.json --baseline-ref 10d05d6 --out results/experiments/runs/verifier_regressions_preview
```

Khi chạy với `--live`, bộ hồi quy này có tối đa 14 bước C trước retry.

Để đo riêng ảnh hưởng của prompt sinh B, dùng `scripts.evaluate.compare_generation` với [hai ca fromisoformat đã khóa nguồn](../data/benchmarks/generation_scope_cases_20261201.json). Công cụ dùng cùng câu hỏi, thứ tự nguồn, schema, cấu hình và model cho hai prompt. Kết quả ghi có kết luận chung hay không, kết luận có dẫn đoạn định nghĩa không, và bản B có nêu ngoại lệ dựa trên cùng định nghĩa và phiên bản hay không. Đây là các dấu hiệu tự động để đọc lại bản B theo từng ca.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate.compare_generation --cases data/benchmarks/generation_scope_cases_20261201.json --baseline-ref 10d05d6 --out results/experiments/runs/generation_scope_preview
```

Chọn thư mục đầu ra mới và thêm `--live` để chạy Gemini. Bộ này có hai ca và tối đa bốn bước B trước retry. Mỗi prompt có một trace JSONL, và `summary.json` tổng hợp kết quả, lỗi API và token.

### Kiểm tra bộ P1.4 ngoại tuyến

Chạy `python -m scripts.evaluate.run_p14 --check-only` từ gói bàn giao có kho thư viện chuẩn Python 3.10–3.12. Lệnh này đối chiếu SHA-256 đã đóng băng, dựng lại nội dung từ bản nháp và phiếu duyệt, kiểm tra các đoạn nguồn và 27 tệp lịch sử. Lệnh không gọi Gemini và không ghi kết quả. Bản clone từ Git cần dựng kho trước theo [hướng dẫn P1.3](../data/corpus/p13_stdlib/README.md).

Khi chạy thực nghiệm từ ZIP, `base_commit` là `null`. Snapshot vẫn lưu mã băm mã nguồn, dữ liệu và cấu hình. Một số lượt lịch sử yêu cầu đúng phiên bản mã đã đóng băng. Khi SHA-256 khác, hãy mở snapshot của lượt đó và giữ nguyên các mã băm gốc.

Khi đóng gói từ Git, danh sách tài liệu và kết quả lấy từ Git. Khi đóng gói lại từ ZIP, chương trình dùng [danh sách bàn giao](../scripts/release/published_files.txt). Tệp cục bộ ngoài danh sách trong `docs/` và `results/` sẽ bị loại. Cập nhật danh sách này khi bổ sung báo cáo công khai.

## Tệp nghiên cứu cục bộ

Git bỏ qua đầu ra mới trong `results/` theo mặc định. Chỉ thêm ngoại lệ cụ thể trong [.gitignore](../.gitignore) cho kết quả công bố hoặc dữ liệu mà demo và công cụ tái lập cần đọc. Lưu bản nháp mới trong `docs/` và dữ liệu làm việc mới trong `data/local/`.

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
