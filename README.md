# Hệ thống hỏi đáp tài liệu kỹ thuật có nhận biết phiên bản và kiểm chứng nguồn

Đồ án RAG hỏi đáp bằng tiếng Việt trên tài liệu Python 3.10 và 3.11. Dự án có ba cấu hình: A tìm trong kho chung, B lọc nguồn theo phiên bản, C kiểm chứng từng nhận định trong đúng bản nháp của B. Tên API và nội dung mã giữ nguyên. Không huấn luyện hay fine-tuning LLM.

## Mở demo bảo vệ

Chạy `run_app.cmd` rồi mở Local URL trong trình duyệt. Ở thanh bên chọn **Ket qua thuc nghiem** để xem 24 câu A/B/C đã chấm. Trang mở sẵn test05. Chọn **Đáp án đã duyệt**, rồi mở **Mã lượt và bằng chứng** dưới B và C để giải thích câu so sánh thiếu Python 3.10. Có thể chọn test07 để minh họa lỗi dịch vụ. Trang này đọc trực tiếp gói trên máy sau khi cài môi trường. [Kịch bản 7 phút và 8 câu phản biện](notes/DIEN_TAP_BAO_VE.md) · [Báo cáo Word](notes/Bao_cao_thuc_nghiem.docx)

## Demo kiểm tra tương thích mã Python

Mở `run_app.cmd`, chọn **Kiểm tra tương thích** ở thanh bên và chọn Python đích **3.11**. Màn hình nạp sẵn `examples/compatibility/rglob_case.py`. Bạn cũng có thể tải một tệp `.py` từ máy. Trong ví dụ, đổi lời gọi ở dòng 18 từ `root.rglob("*.csv", case_sensitive=False)` thành `root.rglob("*.csv")`, rồi nhấn Ctrl+Enter để quét lại.

Bộ quét phân tích AST cục bộ và đối chiếu quy tắc về tham số `case_sensitive` với [tài liệu Path.rglob](https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.rglob). Quy tắc này hỗ trợ đích 3.10, 3.11 và 3.12, nhận diện tên import, bí danh và phép gán Path đơn giản. Kết quả chỉ áp dụng cho quy tắc này. Có thể chạy trực tiếp tệp mẫu bằng Python 3.11 để đối chiếu lỗi thực tế.

## Trạng thái bàn giao

Trạng thái cập nhật ngày **26/11/2026**: đã kiểm tra cài mới từ tệp khóa với **85/85 thư viện khớp phiên bản**, **136/136 kiểm thử đạt**, **7 luồng giao diện đạt** trên bản giải nén và Streamlit trả HTTP 200. [Biên bản cài mới](results/clean_install_20261126.json) · [Trạng thái đầy đủ](PROJECT_STATUS.md)

Mã hiện tại bổ sung thử lại bước tạo câu trả lời A/B, lịch sử hỏi đáp, thử lại từ lịch sử, lọc và phân trang toàn bộ lịch sử; bộ kiểm thử đạt **205/205**. [Hồi quy thử lại A/B](results/generation_retry_20261126.json) · [Kiểm tra lịch sử và khởi động lại](results/history_20261126.json) · [Thử lại từ lịch sử](results/history_retry_20261126.json) · [Bộ lọc lịch sử](results/history_filters_20261126.json) · [Phân trang lịch sử](results/history_pagination_20261126.json). Biên bản cài mới 136 ca mô tả gói ngày 25/11.

Đã nghiệm thu ngày 26/11 trên mã `a716831`: hỏi chế độ C bằng Gemini thật, dừng/khởi động lại Streamlit rồi mở đúng kết quả và nguồn đã lưu, kiểm tra bộ lọc cùng 37 mục lịch sử qua 2 trang. Lượt hỏi thật không phát sinh lỗi dịch vụ; để kiểm tra nút thử lại, một lỗi 503 được mô phỏng trong nhật ký riêng rồi phục hồi bằng Gemini thật, giữ nguyên B. Tổng cộng 3 lần gọi HTTP thật, không phát hiện lỗi cần sửa trong các luồng đã chạy. Thao tác giao diện dùng AppTest; chưa kiểm tra hình ảnh qua trình duyệt. [Biên bản nghiệm thu](results/acceptance_ui_20261126.json)

Mã nguồn cho thu thập, chia đoạn, embedding, A/B/C, giao diện, nhật ký, đóng băng và đánh giá đã được triển khai. Bản phát hành `release-2026-11-25` ở commit `69e9a30` đã đóng gói và kiểm tra khởi động từ thư mục giải nén. [Biên bản gói ứng dụng](results/release_check_20261125.json)

Corpus gồm **3 trang HTML thật**, **368 chunk**, chỉ mục **384 chiều** và snapshot embedding cố định có trong gói đầy đủ. [Biên bản triển khai ban đầu](notes/BAN_GIAO.md) và [báo cáo refactor](notes/REFACTOR.md) giữ số liệu lịch sử theo ngày của từng lượt.

Điểm **đã được chủ dự án duyệt ngày 24/11** là A **6/20**, B **7/20**, C **6/20**. Trang phát lại, báo cáo và slide hiện dùng lượt này. [Báo cáo](notes/BAO_CAO_NGHIEN_CUU.md) · [Slide bảo vệ](notes/Version_Aware_RAG_bao_ve.pptx) · [Nhật ký và điểm đã duyệt](results/test24_gemini_scored_20261124.zip)

Lượt hồi quy **25/11** chạy đủ 24 câu và 72 bản ghi có điểm do **Codex chấm, chưa được người chấm xác nhận**: A **9/20**, B **15/20**, C **12/20**; lỗi dịch vụ lần lượt 7, 5, 8 lượt. Bộ câu hỏi đã dùng trong phát triển nên kết quả này phản ánh hồi quy. [Bảng điểm hồi quy](results/test24_final_20261125_scored.json)

Đã đo riêng độ ổn định bước C trên ba bản B lưu sẵn, mỗi bản lặp ba lần: **9/9 lượt thành công**, trong đó **3/9 thành công lần đầu**, **6/9 phục hồi sau thử lại**, tổng 18 lần gọi API. Đây là mẫu nhỏ trong một khoảng thời gian; kết quả thử lại được lưu riêng với bảng 24 câu. [Phép đo Gemini](results/gemini_stability_20261125.json)

Bộ dev đã duyệt 12/12 câu. Bộ test đã duyệt 24/24 câu và đã đóng băng cho phép so sánh A/B/C. Đề xuất 100 câu, chia 40/60, là kế hoạch mở rộng. [Trạng thái thực nghiệm](PROJECT_STATUS.md)

## 1 Cài môi trường trên Windows

Các lệnh dưới đây dùng **PowerShell**, chạy từ thư mục dự án. Cài Python 3.11 trở lên từ [python.org](https://www.python.org/downloads/windows/) nếu chưa có. Python chạy ứng dụng và hai phiên bản tài liệu được nghiên cứu là hai việc khác nhau.

Trên máy bàn giao, `.venv`, corpus và chỉ mục đã có sẵn: kiểm tra `.env`, chạy `scripts.check_environment`, rồi chuyển đến bước 6. Kết nối Gemini hiện đã sinh và kiểm chứng được câu trả lời. Các lệnh cài dưới đây dành cho môi trường mới. Để tái tạo đúng bộ thư viện đã kiểm tra, ưu tiên `requirements.lock.txt`.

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

Ngày 26/11/2026 đã kiểm tra cài mới trên Windows, Python 3.11.17: tạo venv sạch và tải thư viện bằng `pip install --no-cache-dir -r requirements.lock.txt`. Đủ 85/85 phiên bản khớp khóa, `pip check` đạt, 136/136 kiểm thử đạt. Bản ZIP bàn giao giải nén lại chạy được 7 luồng giao diện qua AppTest, tra cứu offline bằng model trong gói và khởi động Streamlit trả HTTP 200. Lượt này dùng môi trường mới trên cùng máy Windows; kiểm tra bằng các lệnh trực tiếp, chưa chạy `setup.ps1`. [Biên bản cài mới](results/clean_install_20261126.json) · [Nhật ký kiểm thử](results/clean_install_tests_20261126.txt)

Mở `.env` bằng trình soạn thảo trên máy. Điền `GEMINI_API_KEY` và `LLM_MODEL` có thật, được tài khoản hỗ trợ. Không gửi khóa trong chat, không đưa vào Git hoặc ảnh chụp. Lấy khóa tại [Google AI Studio](https://aistudio.google.com/apikey). Dự án không tự chọn một model ID có thể đã hết hỗ trợ. Có thể dùng biến môi trường PowerShell thay `.env`; biến môi trường có ưu tiên cao hơn.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_environment
```

`check_environment` chỉ cho biết khóa đã được cấu hình hay chưa, không hiển thị giá trị. Lần chạy embedding đầu cần tải model; máy không cần GPU cho bộ nhỏ. Không đặt `temperature=0` mặc định; chỉ sửa `llm_temperature` khi model đã chọn hỗ trợ.

Để kiểm tra tên model bằng khóa đã cấu hình, dùng `python -m scripts.list_models`. Model ở lượt chạy thành công mới nhất là `gemini-3.5-flash-lite`. Nếu gặp 404, kiểm tra model và thông báo nhà cung cấp; nếu gặp 403, xử lý quyền project với Google; nếu gặp 503, đó là thông báo quá tải dịch vụ. Không tự động thử nhiều model khi bị từ chối quyền. Khi đổi model giữa các lần thử, chạy mới A/B/C để giữ cùng model, không dùng lại bản nháp B tạo bởi model khác.

`LLM_MIN_INTERVAL_SECONDS` mặc định là 5 giây, giãn thời điểm bắt đầu các yêu cầu Gemini. Các client dùng cùng khóa và model trong một tiến trình chia sẻ lịch gọi này, gồm bước sinh, kiểm chứng và các lần thử lại. Bạn có thể đặt 0..60 giây trong `.env` theo hạn mức tài khoản. Khi chạy nhiều tiến trình, mỗi tiến trình có lịch riêng.

Khi gặp lỗi 500/502/503/504, chương trình chờ tối thiểu 10, 20 rồi 40 giây trước các lần thử lại, cộng một khoảng ngẫu nhiên 0..1 giây. Với 429, chương trình dùng gợi ý chờ từ dịch vụ; khi thiếu gợi ý, thời gian chờ là 60 giây. Lịch chung cũng ghi nhận thời gian chờ sau lỗi cuối cùng để yêu cầu kế tiếp chờ đủ. `LLM_MAX_ATTEMPTS` mặc định là 3 và cho phép 1..4. Mỗi lần gọi thực tế được đếm trong usage; usage của lượt thất bại chưa biết được ghi `usage_complete=false`.

`LLM_TOTAL_TIMEOUT_SECONDS` mặc định là 180 giây cho mỗi bước sinh hoặc kiểm chứng, gồm cả thời gian chờ lịch gọi và các lần thử lại. Timeout của từng lần gọi được giảm theo ngân sách còn lại. Khi dịch vụ yêu cầu chờ lâu hơn ngân sách, ứng dụng trả lỗi và cho phép người dùng thử lại sau.

## 2 Kiểm thử trước khi tải dữ liệu

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m scripts.test_project
.\.venv\Scripts\python.exe -m scripts.demo_offline
```

`scripts.test_project` chạy cùng bộ kiểm thử và lưu kết quả vào `results/software_tests.json`, `results/test-output.txt`. Demo offline dùng test double cho vector và LLM để xác nhận A/B/C nối được với nhau. Nó không trả lời câu hỏi Python thật. Các kiểm thử không gọi API trả phí.

Có thể kiểm tra nhánh hỏi lại bằng CLI mà chưa cần model/API/corpus:

```powershell
.\.venv\Scripts\python.exe -m scripts.ask 'Hướng dẫn dùng asyncio.TaskGroup' --compare
```

Kết quả mong đợi: A/B/C đều `clarify`, không gọi LLM. Nếu thiếu `.venv`, Python 3.8 hiện có chạy được các kiểm thử lõi dùng thư viện đã có; không dùng Python 3.8 để cài/chạy ứng dụng đầy đủ.

## 3 Thu thập bản nhỏ

```powershell
.\.venv\Scripts\python.exe -m src.collect
```

`data/sources.json` chứa ba trang thật: tomllib 3.11, asyncio-task 3.10 và 3.11. Không có trang tomllib 3.10 giả. Bộ thu thập kiểm tra HTTP, Content-Type, URL cuối, phiên bản trong tiêu đề và nội dung chính. HTML nguyên bản lưu dưới `data/raw/`, tên chứa mã băm; manifest lưu nguồn, phiên bản, URL, thời điểm và SHA256. Trang lỗi được ghi trong `results/collect_errors.json` và không được công bố vào manifest mới.

Chạy lại lệnh sẽ dùng snapshot đã có nếu mã băm khớp. `--refresh` chỉ dùng khi chủ đích tạo bản dữ liệu mới; không dùng giữa các lần thực nghiệm đã đóng băng.

## 4 Chia đoạn và rà soát ghi chú lịch sử

```powershell
.\.venv\Scripts\python.exe -m src.chunk
.\.venv\Scripts\python.exe -m scripts.review_history
```

Mô hình mặc định là `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Chương trình đọc `model.max_seq_length` và tokenizer thật. Mục/hàm/lớp được giữ thành đơn vị cha; đoạn con chứa chủ thể, chữ ký, mapping về cha. Code giữ xuống dòng và thụt lề. Ghi chú phiên bản có đoạn riêng chứa nguyên ghi chú và chủ thể, không cắt âm thầm. Nếu một ghi chú vượt cả cửa sổ mô hình, chương trình dừng để bạn chọn mô hình dài hơn thay vì mất thông tin.

Revision đã cố định trong config là `e8f8c211226b894fcb81acc59f3b34ba3efd5f42`; giới hạn thực tế là 128 token. Cache nằm trong `.cache/huggingface` của dự án. Bước chia đoạn được phép tải model; bước hỏi/lập chỉ mục chỉ nạp bản đã có để tránh âm thầm đổi model. Nếu Xet bị đứng trên Windows, dự án mặc định dùng HTTPS tiêu chuẩn; không cần HF token để tải model công khai này.

`chunk_tokens=100` là mục tiêu cho đoạn thông thường; ghi chú nguyên khối có thể dài hơn mục tiêu nhưng không vượt `max_seq_length`. Đoạn mã rất dài có thể trải qua nhiều chunk; xem `parents.jsonl` để đọc toàn bộ mã. Không sao chép một chunk giữa dòng rồi coi đó là chương trình hoàn chỉnh.

Đọc `data/history_review_draft.json`, mở URL gốc và đối chiếu chủ thể, nội dung, phiên bản. Chỉ giữ các ghi chú thật sự cần dùng; không duyệt hàng loạt mọi ghi chú. Với một mục đã kiểm tra:

- Giữ nguyên `candidate_id`, `text`, `source_sha256` và URL của nguồn gốc.
- Điền `history_targets`, chẳng hạn `["3.10", "3.11"]` **chỉ khi nguồn hỗ trợ sự kiện lịch sử đó**.
- Đổi `review_status` thành `human_reviewed`, điền `reviewer` và `reviewed_at` thực tế.
- Lưu các mục đã duyệt thành mảng JSON trong `data/history_reviews.json`.

Chạy lại `src.chunk` sau khi duyệt. Không dùng đáp án tập test để gán nhãn lịch sử. Khi chưa có ghi chú được duyệt, B/C có thể trả `insufficient_evidence` cho câu hỏi về tính năng chưa xuất hiện ở bản cũ; đó là hành vi chủ đích.

## 5 Lập chỉ mục và kiểm tra tìm kiếm

Trong ứng dụng, chọn **Tra cứu nguồn** để nhập câu hỏi và xem trực tiếp các đoạn tài liệu đúng phiên bản. Chức năng này dùng chỉ mục và embedding cục bộ, chạy được khi Gemini mất kết nối.

Với `retrieval_ranking=api_anchor_context`, hệ thống ưu tiên các đoạn thuộc mục tài liệu khớp tên API trong câu hỏi, xếp theo cosine trong mỗi mục. Ví dụ, `asyncio.wait_for` khớp trực tiếp với mục cùng tên. Cách viết ngắn `wait_for()` được dùng khi nó xác định duy nhất một API trong chỉ mục. Hệ thống lấy xen kẽ hai đoạn đầu của mỗi API, bổ sung đoạn tiếp nối khi câu bị ngắt, rồi tiếp tục lấy các đoạn còn lại trong các mục khớp tên trước khi lấy nguồn ở mục khác. B/C lọc phiên bản trước khi xếp hạng và vẫn giới hạn năm đoạn mỗi phiên bản cùng ngân sách ngữ cảnh. Trường `score` trong log là điểm cosine. Cấu hình cũ thiếu khóa này dùng cách xếp hạng cosine ban đầu.

Để đối chiếu hai cách xếp hạng trên cùng tập đã duyệt, chạy các lệnh dưới đây. Chỉ số đếm câu có đủ ít nhất một bộ nguồn chuẩn trong các đoạn thực sự được gửi sau khi áp dụng ngân sách ngữ cảnh. Dùng `--out <file.json>` để lưu ID và thứ hạng theo từng câu.

Nếu câu hỏi chưa ghi tên đầy đủ hoặc lời gọi hàm, chế độ `api_anchor_context` nhận diện tên ngắn dạng từ riêng như `shield` khi tên đó xác định duy nhất một API trong corpus. Tên đầy đủ và lời gọi hàm có ưu tiên cao hơn các từ đơn. Với câu so sánh, bước sinh yêu cầu mỗi phiên bản có nhận định và nguồn hỗ trợ tương ứng; khi thiếu căn cứ cho một phiên bản, hệ thống trả thiếu bằng chứng.

Schema gửi cho Gemini giới hạn `evidence_ids` vào đúng ID nguồn đã cấp và `applies_to` vào phiên bản được hỏi. Sau khi nhận phản hồi, chương trình tiếp tục kiểm tra cấu trúc và mã nguồn trích dẫn trước khi công bố câu trả lời.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate retrieval --split dev --ranking cosine
.\.venv\Scripts\python.exe -m scripts.evaluate retrieval --split dev --ranking api_anchor
.\.venv\Scripts\python.exe -m scripts.evaluate retrieval --split dev --ranking api_anchor_context
```

```powershell
.\.venv\Scripts\python.exe -m src.retrieve
.\.venv\Scripts\python.exe -m src.retrieve --query 'tomllib trong Python 3.11 có ghi TOML không?' --version 3.11 --mode B
.\.venv\Scripts\python.exe -m scripts.inspect_corpus --contains 'New in version 3.11' --parent
.\.venv\Scripts\python.exe -m scripts.check_data
```

Mỗi vector tương ứng chính xác một `chunk_id`. Metadata chỉ mục lưu mã băm chunks/vector, thứ tự ID, model, revision và tokenizer. Dữ liệu hoặc thứ tự bị thay đổi làm chương trình từ chối dùng chỉ mục cũ. Khi đổi model hoặc chunk, chạy lại cả `src.chunk` và `src.retrieve`.

B lọc tập ứng viên trước top-k. Với so sánh, B lấy tối đa 5 đoạn mỗi phiên bản rồi khử trùng; A lấy tối đa 10 toàn kho. Hai bên có chung ngân sách serialized evidence, được đếm bằng tokenizer embedding. Đây là thước đo ngữ cảnh nhất quán để so sánh, **không phải** số token tính tiền của Gemini. Token thực nhận từ API được ghi riêng trong log. Điểm cosine chỉ dùng xếp hạng, không phải xác suất đúng.

Ngân sách hiện tại là 1.500 token cho một phiên bản và 3.000 token khi so sánh, áp dụng giống nhau cho A/B/C. Đã điều chỉnh trên câu phát triển vì mức 1.000 token cũ loại đoạn xếp thứ 5 dù tổng năm đoạn chỉ dài 1.057 token; đoạn bị loại chứa câu phủ định quyết định đáp án. Đây là điều chỉnh dev, không phải kết quả cải thiện trên test độc lập.

## 6 Chạy A B C và giao diện

```powershell
.\.venv\Scripts\python.exe -m scripts.ask 'tomllib trong Python 3.11 có ghi TOML không?' --versions 3.11 --compare
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Có thể mở `run_app.cmd` để chạy giao diện. Bản bàn giao đã kiểm tra server local và biểu mẫu; Browser tích hợp không khả dụng nên chưa kiểm tra ảnh chụp giao diện trong Browser.

Streamlit sẽ hiển thị URL local của ứng dụng. Giao diện có câu hỏi, phiên bản, A/B/C, nguồn, trích đoạn, điểm truy xuất và verdict. Chọn chạy cả ba để B/C dùng cùng một bản nháp. Nếu bạn tự bấm B rồi C ở hai lượt độc lập, mỗi lượt có thể sinh khác nhau; không dùng cách đó để so sánh thực nghiệm.

Ở chế độ C, bộ kiểm chứng đọc câu hỏi gốc cùng các nhận định và bằng chứng của B trong một lần gọi. Trường `question_coverage` ghi bản nháp đã trả lời đủ yêu cầu hay chưa và lý do. Khi bản nháp bỏ sót điều người dùng hỏi, C trả `insufficient_evidence`. Có thể mở **Chi tiết truy xuất và kiểm chứng** để xem lý do cùng kết quả chấm từng nhận định.

Nếu B đã có câu trả lời và C gặp lỗi dịch vụ tạm thời, nhấn **Thử lại kiểm chứng** để tiếp tục với đúng bản nháp và nguồn đã lưu. Mỗi lần thử có mã lượt mới dẫn về lượt C trước đó. Usage hiển thị cộng cả các lần kiểm chứng đã thất bại; log vẫn giữ từng lượt. Khi đổi model hoặc cấu hình, ứng dụng yêu cầu chạy lại câu hỏi.

Nếu A hoặc B lỗi dịch vụ tạm thời ở bước sinh, nhấn **Thử lại tạo câu trả lời**. Ứng dụng dùng đúng câu hỏi, phiên bản và nguồn đã lưu, kể cả khi ô nhập đang có nội dung sửa nhưng chưa gửi. Thử lại A giữ nguyên kết quả B/C; thử lại B sẽ kiểm chứng C từ bản B vừa tạo nếu đang chạy so sánh. Ở chế độ chỉ C, cùng nút này phục hồi bước B bị lỗi trước khi kiểm chứng. Mỗi lượt có mã mới, giữ lịch sử gọi và cộng cả usage thất bại; lỗi vĩnh viễn không có nút thử lại. Khi model, cấu hình hoặc prompt sinh đổi, cần gửi lại câu hỏi. Các thao tác thử lại trong giao diện được lưu riêng, không cập nhật điểm thực nghiệm đã đóng băng.

Chọn **Lịch sử hỏi đáp** ở thanh bên để tìm và mở lại câu hỏi, kết quả A/B/C và nguyên văn nguồn sau khi tắt ứng dụng. Dữ liệu được đọc từ `results/runs/application.jsonl`, không gọi Gemini hoặc nạp model embedding. Các lượt mới được nhóm theo lần gửi; câu hỏi giống nhau ở hai lần gửi vẫn tách riêng. Với nhật ký cũ thiếu thông tin nhóm, A và cặp B/C có thể hiển thị thành hai mục.

Kết hợp ô tìm câu hỏi với **Phiên bản Python** và **Trạng thái kết quả** để thu hẹp danh sách. Để trống ô lọc để xem tất cả; chọn nhiều giá trị trong cùng ô để mở rộng kết quả. Chọn 3.10 hoặc 3.11 cũng lấy câu so sánh có phiên bản đó; có lựa chọn riêng cho câu so sánh và câu chưa chọn phiên bản. Trạng thái xét theo kết quả mới nhất của A/B/C: lọc lỗi sẽ lấy lượt hỏi còn ít nhất một cấu hình báo lỗi, giữ đủ A/B/C để đối chiếu và bỏ các lỗi cũ đã phục hồi. Dùng **Xóa bộ lọc** để trở về toàn bộ danh sách. Nếu thử lại làm kết quả không còn khớp bộ lọc trạng thái, ứng dụng bỏ riêng bộ lọc đó và báo rõ, giữ nguyên câu tìm kiếm và phiên bản đang lọc.

Lịch sử hiển thị kết quả mới nhất cùng mục **Các lần đã lưu của câu hỏi này** để xem các lần thử trước. Nếu B mới chưa có C tương ứng, ứng dụng báo rõ và giữ C cũ trong phần các lần đã lưu. Nút **Đưa câu hỏi vào biểu mẫu** điền lại câu hỏi và phiên bản; chỉ gửi yêu cầu khi bạn nhấn **Tra cứu**. Dòng lỗi hoặc ghi dở được bỏ qua khi đọc; lượt ghi tiếp theo được tách thành dòng mới. Nhật ký hỏi đáp cá nhân được loại khỏi Git và gói bàn giao.

Toàn bộ lịch sử được chia thành **25 lượt hỏi mỗi trang**, gồm cả các lượt cũ hơn 500 bản ghi. Dùng **Trang trước**, **Trang sau** hoặc nhập số **Trang** để chuyển; nhóm A/B/C cùng các lần thử luôn nằm trong một lượt hỏi. Tìm kiếm và bộ lọc áp dụng trên toàn bộ lịch sử trước khi chia trang. Đổi bộ lọc sẽ trở về trang đầu; thử lại từ trang cũ sẽ tự mở kết quả mới. Hiện nhật ký JSONL được quét và đọc vào bộ nhớ trước khi chia trang; phân trang giới hạn danh sách hiển thị.

Với lỗi dịch vụ tạm thời đủ dữ liệu, lịch sử có nút **Thử lại tạo câu trả lời A/B** hoặc **Thử lại kiểm chứng C**. Thử lại A giữ nguyên B/C; thử lại B tạo C đi kèm từ đúng bản B vừa phục hồi; thử lại C dùng nguyên bản B đã lưu. Nếu B đã được lưu nhưng C bị gián đoạn, dùng **Tiếp tục kiểm chứng C**. Chỉ thao tác nhấn nút mới gọi Gemini. Kết quả mới được lưu thêm, cộng usage của các lần thất bại và tự được chọn để xem; mở trang hoặc tải lại không tự gửi tiếp. Lượt đã có kết quả mới hơn, lỗi vĩnh viễn, dữ liệu thiếu hoặc khác model/cấu hình/prompt sinh không được ghép để thử lại; khi đó hãy đưa câu hỏi vào biểu mẫu để gửi yêu cầu mới.

C chỉ trả bản nháp khi mọi claim được đánh giá `supported`. Claim bị `contradicted` hoặc `insufficient` làm kết quả thành `insufficient_evidence`. API/JSON/schema lỗi luôn là `error`. JSON hợp lệ và nhãn supported không chứng minh đúng tuyệt đối; cần người chấm bằng nguồn gốc.

Chạy `python -m scripts.check_llm` để thử một câu phát triển qua A/B/C. Lệnh này giới hạn một attempt cho mỗi bước, tối đa ba request sinh/kiểm chứng; SDK automatic continuation được tắt. Nó lưu `results/live_smoke.json`, không phải bảng chất lượng trên test độc lập. Có thể dùng `--mode B` để chỉ kiểm tra một lần sinh khi chẩn đoán kết nối. Nếu chỉ verifier bị lỗi tạm thời, `--retry-verification` gửi một request kiểm chứng lại trên đúng bản nháp/nguồn B đã lưu, không sinh lại B; kết quả kiểm chứng trước được giữ trong `previous_verification_records` và trace. Không dùng việc thử lại có chọn lọc này trong phép đo test đã đóng băng.

Giao diện chỉ cache model/chỉ mục, khóa cache gồm cấu hình và mã băm dữ liệu. Không cache câu trả lời, tránh lẫn câu hỏi, phiên bản hoặc chế độ. `results/runs/application.jsonl` lưu trạng thái, bản nháp, bằng chứng, prompt, verdict, model trả về, thời gian và usage. Không chia sẻ log nếu câu hỏi có thông tin riêng.

## 7 Chuẩn bị dữ liệu đánh giá

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate validate
```

12 câu dev là đề xuất có nguồn để bạn rà soát, chưa phải gold. Với từng câu có đáp án, mở nguồn, xác nhận `gold_claims`, điền `acceptable_evidence_sets` bằng ID thật từ corpus. Mỗi danh sách con là **một bộ bằng chứng đủ cho toàn bộ đáp án**; nhiều danh sách con là những bộ thay thế. Không tự bịa ID. Với câu không trả lời, ghi `rationale` và hành động mong đợi. Điền thông tin người/ngày rà soát thật.

Đã tạo `data/dev_evidence_candidates.jsonl` với các đoạn gợi ý truy xuất cho 12 câu và `data/history_review_draft.json` với 67 ghi chú chờ rà soát. Đây là gợi ý để mở nguồn kiểm tra, chưa được tự động đưa vào gold hoặc history_note. Khi dựng corpus mới có thể tạo lại bằng `scripts.prepare_dev_review --out <file_mới>` và `scripts.review_history --out <file_mới>`.

Tạo test từ các nhóm API/sự kiện chưa dùng điều chỉnh. Mọi câu diễn đạt lại, câu phiên bản cũ/mới của cùng sự kiện nằm cùng `group_id` và cùng split. Kiểm tra tự động bắt nhóm trùng và câu trùng nguyên văn; vẫn cần người rà soát các cách diễn đạt gần nghĩa. Không đưa gold vào corpus/prompt.

Khi cần mở rộng:

```powershell
.\.venv\Scripts\python.exe -m src.collect --sources data/sources_extended.json
.\.venv\Scripts\python.exe -m src.chunk
.\.venv\Scripts\python.exe -m src.retrieve
```

Danh sách mở rộng tải các trang re, math, builtins ở cả hai phiên bản. Chọn các mục cụ thể và các nhóm câu hỏi có kiểm soát; không tuyên bố đã đánh giá toàn bộ thư viện chỉ vì đã tải trang. Rà lại các ID bằng chứng sau mỗi lần dựng corpus.

## 8 Đóng băng chạy và chấm thủ công

Xem chi tiết mẫu số và hướng dẫn chấm tại [notes/CHAM_DIEM.md](notes/CHAM_DIEM.md).

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate freeze --split test --out results/frozen/test_v1 --repeats 1 --seed 2026
.\.venv\Scripts\python.exe -m scripts.evaluate run --frozen results/frozen/test_v1
.\.venv\Scripts\python.exe -m scripts.evaluate review-template --runs results/frozen/test_v1/runs.jsonl --questions results/frozen/test_v1/questions.jsonl --out results/frozen/test_v1/reviews.jsonl
```

Để diễn tập trên dev, dùng `--split dev --out results/frozen/dev_v1` để tập quy trình. Freeze từ chối tập rỗng, câu chưa được người rà soát hoặc gold thiếu bằng chứng. Nó băm mã nguồn, dữ liệu gốc, câu hỏi, cấu hình, prompt, chỉ mục và ghi phiên bản thư viện/model. Chạy sẽ từ chối nếu những thành phần này thay đổi. Mỗi snapshot chỉ bắt đầu một lần; nếu bị ngắt, giữ log, công bố lần chạy chưa hoàn tất và tạo snapshot/lần chạy mới, không âm thầm ghi đè.

Đọc `reviews.jsonl` cùng log và nguồn, điền các trường chấm, tên/ngày người chấm, chuyển `review_status` sau khi chấm thật. Không sao chép nhãn của verifier vào phiếu chấm. Sau đó:

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate summarize --runs results/frozen/test_v1/runs.jsonl --questions results/frozen/test_v1/questions.jsonl --reviews results/frozen/test_v1/reviews.jsonl --out results/frozen/test_v1/metrics.json
```

Kết quả gồm JSON theo toàn tập/từng group và bảng Markdown. Nếu mẫu số 0 hoặc chưa chấm đủ, giá trị là `null`/`N/A`, không tự gán 0 hay 100%. Lỗi dịch vụ vẫn ở mẫu số đầu cuối; báo tỷ lệ lỗi riêng. C có chi phí B cộng kiểm chứng dù thí nghiệm tái sử dụng B để tiết kiệm lượt gọi. Nếu usage của yêu cầu lỗi không biết, `usage_complete=false`; số token ghi được là phần quan sát, không coi đó là hóa đơn đầy đủ.

Khi chỉ thay bộ kiểm chứng, dùng `python -m scripts.recheck_verifier --frozen <thu_muc_snapshot> --out <thu_muc_moi>`. Lệnh chạy C trên từng bản B của snapshot. Chỉ các bản B có câu trả lời mới cần gọi Gemini. Thư mục kết quả chứa `trace.jsonl` và `summary.json` với quyết định của C trước và sau, mã bản nháp và số lần gọi thêm.

Để thử lại những bản B đã trả lời nhưng bước C gặp lỗi LLM, thêm `--retry-errors-from <thu_muc_kiem_chung_day_du>` và chọn một thư mục mới cho `--out`. Mỗi kết quả thử lại dẫn về mã lượt C đã gặp lỗi.

## 9 Đóng gói và khởi động bản giải nén

Bản đã kiểm tra là `rag_phien_ban_final_20261125.zip`, gồm 150 tệp, dung lượng 416,24 MiB, SHA256 `336a27831e60959dea5c6becc57b04118c5904bad20b6887a5a1df665e2a9067`. Gói này lưu trạng thái ngày 25/11; tài liệu và biên bản cài mới ngày 26/11 nằm trong repo hiện tại.

Để tạo gói mới kèm model embedding đã cố định, chạy lệnh dưới đây từ thư mục dự án. Chọn tên chưa tồn tại; công cụ từ chối ghi đè gói cũ.

```powershell
.\.venv\Scripts\python.exe -m scripts.package_project --include-embedding-model --out ..\rag_phien_ban_updated.zip
```

Gói kèm mã nguồn, corpus, chỉ mục, các trang ứng dụng và snapshot embedding đang dùng. Khi giải nén, giữ nguyên thư mục `.cache` bên trong dự án để tra cứu nguồn offline. Máy mới cần cài Python 3.11 trở lên và cài thư viện theo mục 1 hoặc `setup.ps1`, sau đó mở `run_app.cmd`.

Trang kết quả đã lưu, Nhật ký demo, Kiểm tra tương thích và Tra cứu nguồn dùng được khi cài xong thư viện. Để hỏi đáp qua Gemini, tạo `.env` từ `.env.example` rồi điền khóa và model trên máy sử dụng.

## Cấu trúc mã nguồn

| File | Trách nhiệm |
|---|---|
| `src/collect.py` | Tải và xác minh HTML, manifest |
| `src/chunk.py` | Trích nội dung, chia đoạn, tạo ứng viên history_note |
| `src/embedding.py`, `src/retrieve.py` | Tokenizer, vector, chỉ mục, xếp hạng |
| `src/version_policy.py` | Chuẩn hóa yêu cầu và điều kiện hợp lệ nguồn |
| `src/llm_client.py` | Gemini, timeout, retry giới hạn, usage |
| `src/generate.py` | Prompt chung A/B, schema claim, dựng câu trả lời |
| `src/verify.py` | Kiểm tra quy tắc và schema verdict ngữ nghĩa |
| `src/pipeline.py` | Điều phối A/B/C, tái sử dụng B, log |
| `src/evaluation.py`, `scripts/evaluate.py` | Đóng băng, chạy cặp, phiếu chấm, chỉ số |
| `app.py` | Giao diện tiếng Việt |
| `src/history.py`, `src/history_ui.py` | Đọc nhật ký, nhóm lượt hỏi, tìm kiếm và mở lại kết quả đã lưu |
| `src/history_actions.py` | Kiểm tra bản ghi và thực hiện thử lại lỗi từ lịch sử trên đúng dữ liệu đã lưu |
| `tests/` | Kiểm thử logic với dữ liệu giả lập |
| `notes/` | Hướng dẫn đọc mã, chấm điểm, khung báo cáo, bàn giao |

## Nguồn đối chiếu kỹ thuật

Đã đọc tài liệu chính thức ngày 20–21/10/2026, kiểm tra cấu hình với SDK Google GenAI 2.32.0 và chạy thành công luồng A/B/C bằng API thật trên một câu phát triển.

- [Google GenAI SDK](https://googleapis.github.io/python-genai/): `models.generate_content`, `response_json_schema`, client và response. Dự án chọn API có tài liệu này; không sao chép máy móc ví dụ `interactions` trong bản hướng dẫn Word.
- [Google structured outputs](https://ai.google.dev/gemini-api/docs/structured-output): schema không thay thế việc kiểm tra nội dung.
- [Sentence Transformers](https://www.sbert.net/examples/sentence_transformer/applications/computing-embeddings/README.html): embedding và giới hạn `max_seq_length`.
- [tomllib 3.11](https://docs.python.org/3.11/library/tomllib.html), [asyncio 3.10](https://docs.python.org/3.10/library/asyncio-task.html), [asyncio 3.11](https://docs.python.org/3.11/library/asyncio-task.html): nguồn bản nhỏ.

Nếu thay SDK, model, tokenizer hoặc cách chia đoạn, kiểm tra lại rồi đóng băng thí nghiệm mới. Không sửa từ lỗi test rồi tiếp tục gọi kết quả cũ là kiểm thử độc lập.
