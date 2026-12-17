# Kiểm tra tương thích mã Python

[Trang chính](../README.md) · [Trạng thái dự án](PROJECT_STATUS.md)

Thử trên giao diện trước khi dùng CLI để xuất và kiểm tra bản vá. Chạy các lệnh từ thư mục gốc của dự án.

## Demo kiểm tra tương thích mã Python

Thử `import math; math.sumprod([1], [2])` với đích 3.11 rồi đổi sang 3.12. Cảnh báo chỉ xuất hiện ở bản cũ. Bộ quét nhận diện thêm `itertools.batched`, `pathlib.Path.walk`, `pathlib.Path.is_junction`, `typing.override`, `types.get_original_bases`, `asyncio.eager_task_factory`, `asyncio.create_eager_task_factory`, `sys.exception`, `typing.Self`, `enum.StrEnum`, `datetime.UTC`. Xem [thay đổi 3.12](https://docs.python.org/3.12/whatsnew/3.12.html) và [thay đổi 3.11](https://docs.python.org/3.11/whatsnew/3.11.html). Phạm vi giới hạn ở các quy tắc đã khai báo.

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
