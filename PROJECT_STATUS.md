# P1 · Mở rộng dự án từ ngày 13/12/2026

Tập trung truy xuất tiếng Việt. [Tìm API khi chưa biết module](data/p1_discovery/README.md) giúp B lấy đủ nguồn cho 29/32 cách hỏi phát triển và 10/16 cách hỏi thuộc nhóm API khác. B giữ 11/12 câu phát triển nhiều ý và 7/24 câu kiểm tra chéo cũ. Giữ cấu hình P0 làm mặc định. Xem [công việc tiếp theo](NEXT_STEPS.md).

Trên [12 họ module mới](data/p1_discovery_families/README.md), B giảm từ 7/24 xuống 5/24 cách hỏi đủ bằng chứng. Chưa chọn cấu hình thử nghiệm làm mặc định.

## Kết quả P0 ngày 13/12/2026

Đã chọn mã ứng dụng `7b46464` và kho 80.803 đoạn. Windows đạt 685 ca qua hai lượt, gồm 3 ca tích hợp. Gói P0 đã qua 7/7 luồng demo dùng phản hồi mô phỏng. [Kế hoạch, giới hạn và biên bản P0](data/final24_20261212/README.md)

Đã duyệt 24 câu và chạy Gemini thật đủ 72 lượt. AI đề xuất điểm cho 47 lượt trả lời, người dùng xác nhận theo lô. Trên 20 câu cần trả lời, A đạt 14, B đạt 15 và C đạt 14. C gặp một lỗi 503. Cả ba đạt 8/8 câu so sánh và 0/4 câu mô tả theo tiêu chí đủ ý. Với 4 câu mô tả, mỗi cấu hình từ chối 3 câu và trả lời thiếu ý 1 câu. Mẫu này còn nhỏ.

Hồ sơ cục bộ gồm [snapshot P0](results/frozen/p0_20261213/freeze.json) và [phân tích theo cặp](results/runs/p0_20261212/batch_confirmation_20261213/metrics.md). Mốc 6/6 dưới đây chỉ đo tiến độ mở rộng tính năng trước P0.

## Kế hoạch mở rộng trong hai tuần, 11–24/12/2026

Mục tiêu là giúp người dùng tìm lại câu hỏi tiếng Việt và kiểm tra được từng nguồn khi so sánh Python 3.10 với 3.11. Chia công việc thành sáu mốc. Mỗi mốc hoàn thành khi đạt tiêu chí ở cột cuối.

| Ngày | Công việc | Tiêu chí hoàn thành |
|---|---|---|
| 11/12 | Sửa tìm kiếm lịch sử với Unicode tổ hợp, bổ sung tìm không dấu. | Tìm được cùng câu bằng cả hai dạng Unicode và từ khóa không dấu qua giao diện. Chạy lại bộ test và kiểm tra phụ thuộc. |
| 12–14/12 | Đối chiếu nguồn theo từng phiên bản cho câu so sánh về `asyncio.wait`, rồi thêm hai câu phát triển có đáp án từ corpus. | Với cả ba câu, lưu đoạn nguồn, URL và nhận định mong đợi riêng cho 3.10 và 3.11. |
| 15–17/12 | Kiểm tra C khi câu trả lời B thiếu một vế so sánh hoặc gán nguồn sai phiên bản. Sửa các trường hợp lọt. | Chạy ba câu của mốc trước với bản B đúng và hai biến thể sai mỗi câu. C phải giữ ba bản đúng và chặn sáu bản sai. |
| 18–20/12 | Hiển thị nguồn theo phiên bản trong kết quả so sánh và khi mở lại lịch sử. | Kiểm thử giao diện cho kết quả có đủ hai nguồn và trường hợp thiếu một nguồn. Mỗi trích dẫn mở đúng URL đã lưu. |
| 21–22/12 | Chạy ba câu so sánh với Gemini thật qua A/B/C, đối chiếu từng nhận định với đoạn nguồn. | Có chín kết quả, ghi riêng lỗi dịch vụ và lần thử lại. Báo cáo số câu đúng và số câu đủ nguồn hai phiên bản. |
| 23–24/12 | Sửa lỗi còn tái hiện, chạy toàn bộ hồi quy, đóng gói và thử cài từ thư mục trống. | Bộ test đạt, ứng dụng khởi động được và mở lại được một kết quả so sánh từ lịch sử. Lưu biên bản cho đúng bản đóng gói. |

### Kết quả tuần 1

Đã hoàn thành ba mốc đầu. Tìm kiếm lịch sử nhận cả từ khóa không dấu và tiếng Việt dùng dấu tổ hợp. Bộ so sánh phát triển có ba câu về `asyncio.wait()`, `asyncio.wait_for()` và `int.to_bytes()`. Mỗi câu lưu hai đoạn từ corpus cùng mã đoạn, URL và đáp án mong đợi cho từng phiên bản. [Ba câu và sáu đoạn nguồn](data/comparison_dev_20261211.json)

Ở lần chạy đầu, C loại nhầm câu trả lời đúng về tham số bắt buộc và mặc định của `int.to_bytes()`. Sau khi sửa quy tắc đọc câu tiếng Việt, kiểm thử offline giữ 3/3 bản đúng, chặn 3/3 bản thiếu nhận định cho Python 3.11 và 3/3 bản dùng nguồn 3.10 cho nhận định về 3.11. Phản hồi mô hình trong các ca này được giả lập để kiểm tra quyết định của C. [Kiểm thử so sánh](tests/test_comparison_coverage.py)

### Kết quả tuần 2

Đã hoàn thành cả ba mốc của tuần. Kết quả A/B/C và lịch sử hỏi đáp nhóm trích dẫn theo phiên bản tài liệu, kèm URL gốc. Nếu bản trả lời chỉ dẫn nguồn cho một phiên bản, giao diện ghi rõ phiên bản còn thiếu.

Gemini thật trả lời đúng nội dung ở 8/9 kết quả ban đầu. A từ chối câu về ngoại lệ của `asyncio.wait_for()`. Sau khi ưu tiên đoạn mô tả trực tiếp ngoại lệ, chạy lại riêng câu đó cho ba kết quả đúng, đều có URL nguồn 3.10 và 3.11. Riêng A có lỗi dấu tiếng Việt; bước diễn giải đã sửa đúng trên bản nháp lưu lại và giữ nguyên tên ngoại lệ, phiên bản, mã nguồn trích dẫn. Hai câu còn lại dùng kết quả của lượt đầu. Tổng cộng 17 yêu cầu HTTP, gồm 4 lần tự thử lại. Đây là ba câu phát triển được Codex đối chiếu với sáu đoạn nguồn.

Tiến độ đợt mở rộng đạt **6/6 mốc (100%)**. Commit `b9ee6ae` đạt 679/679 kiểm thử khi chạy lại trên Windows. GitHub Actions trên Ubuntu đạt 676 kiểm thử trong job chính và 3 ca tích hợp trong job tương thích. [Lượt chạy GitHub Actions](https://github.com/tranminhchien2005/version-aware-rag/actions/runs/48919129602)

Gói bàn giao đã cài được từ thư mục trống, đạt 7/7 luồng demo và mở lại được câu so sánh có trích dẫn Python 3.10 và 3.11. SHA-256 của ZIP là `0d8beb9897f5c0304c0b24f059617b6918287833f166bf12e70d4c4a1a7b699b`. [ZIP trên máy Windows](../releases/rag_phien_ban_rga5wrqobhn.zip)

## Trạng thái dự án ngày 01/12/2026

Ứng viên bàn giao ngày 30/11 đã được đóng gói kèm corpus đang hoạt động và model embedding. Giải nén sang thư mục riêng, chạy `setup.ps1` hai lần với môi trường Python mới đều thành công, giữ nguyên file khóa và khớp đủ 85 gói. Bản giải nén đạt 356/356 test, truy xuất thật, phát lại kết quả và mở lịch sử trong phiên mới. Streamlit trả HTTP 200. Toàn bộ 1.251 tệp trong gói giữ nguyên nội dung sau kiểm tra.

Bản phát hành `release-2026-11-25` ở commit `69e9a30`. Tài liệu và biên bản cài mới ngày 26/11 bổ sung sau mốc phát hành. Biên bản bàn giao tháng 10 và các báo cáo có ngày cụ thể giữ nguyên số liệu lịch sử.

| Hạng mục | Đã xác minh | Giới hạn hoặc việc còn lại |
|---|---|---|
| Pipeline | A/B/C, truy xuất theo tên API, kiểm tra độ phủ câu hỏi và thử lại C trên đúng bản B đã qua hồi quy. | Corpus hiện tại giới hạn phạm vi câu hỏi có bằng chứng. |
| Thử lại tạo câu trả lời | Lỗi dịch vụ tạm thời của A/B có thể thử lại trên nguồn đã lưu; B phục hồi tạo C đi kèm mới, A phục hồi giữ nguyên B/C. Chế độ chỉ C cũng phục hồi được B bị lỗi. | Giữ số lần gọi/usage thất bại và mã liên kết; đổi model, cấu hình hoặc prompt cần gửi lại câu hỏi. |
| Lịch sử hỏi đáp | Tìm và mở lại câu trả lời, nguồn, A/B/C cùng các lần thử từ nhật ký trên đĩa. Đã kiểm tra phiên giao diện mới và tiến trình Python mới; dòng ghi dở không làm mất lượt ghi tiếp theo. | Nhật ký cũ có thể thiếu thông tin nhóm A với B/C. Đưa vào biểu mẫu cần nhấn Tra cứu để gửi lại. |
| Thử lại từ lịch sử | Lỗi tạm thời A/B và C có nút thử lại từ dữ liệu trên đĩa; tiếp tục C khi B đã lưu mà C gián đoạn. Giữ lượt cũ, cộng usage và tự mở kết quả mới. | Chỉ nhấn nút mới gọi Gemini; bản ghi lỗi thời, thiếu dữ liệu hoặc khác model/cấu hình/prompt sinh cần gửi câu hỏi mới. |
| Bộ lọc lịch sử | Kết hợp tìm câu hỏi với nhiều phiên bản và trạng thái; có lựa chọn câu so sánh/chưa chọn phiên bản, số kết quả và nút xóa bộ lọc. | Xét trạng thái mới nhất, giữ toàn bộ A/B/C của lượt khớp; khi thử lại đổi trạng thái, chỉ bỏ bộ lọc trạng thái nếu cần để xem kết quả mới. |
| Phân trang lịch sử | Mở toàn bộ nhật ký, 25 lượt hỏi/trang, có trước/sau và nhập số trang; bộ lọc áp dụng toàn bộ dữ liệu. Đã kiểm tra với 651 bản ghi và thử lại từ trang 25. | Nhật ký được đọc vào bộ nhớ trước khi nhóm/lọc/chia trang; chưa có chỉ mục riêng cho nhật ký rất lớn. |
| Nghiệm thu 26/11 | Gemini thật trả lời chế độ C về file nhị phân của tomllib.load, nguồn khớp corpus. Đã dừng/mở lại server, xem đúng kết quả cùng 37 mục qua 2 trang, lọc và phục hồi kiểm chứng bằng Gemini thật sau lỗi 503 mô phỏng riêng. | 3 lần gọi HTTP thật; lỗi 503 được tiêm để kiểm tra nút thử lại, không phải sự cố tự phát của nhà cung cấp. AppTest không thay thế kiểm tra hình ảnh trình duyệt. |
| Corpus đầy đủ | Đã kích hoạt 933 HTML: 461 trang Python 3.10, 472 trang Python 3.11; 80.803 đoạn × 384 chiều. Giữ nguyên 368 đoạn gốc, gold và 39 tệp frozen. | 7.488 ứng viên lịch sử chờ duyệt; 144 ghi chú dài được chia không mất nội dung. Chưa công bố history_note nào. |
| Tra cứu trên corpus mới | Ánh xạ bổ sung 3.996 mục ký hiệu theo phiên bản (2.114 tên), gồm 2.917 mục C API. 48/48 truy vấn C API mới lấy đủ chữ ký và khối mô tả đầu; 102/102 truy vấn API cũ tìm đúng chủ thể. Ba ca thiếu anchor trước đây có nguồn mô tả và bằng chứng áp dụng đầy đủ. | Giữ nguyên chunk và URL trích dẫn gốc; ánh xạ ghi riêng khoảng văn bản và URL định nghĩa thật. Đây là kiểm tra truy xuất offline, chưa phải điểm đáp án Gemini cho C API. |
| Bảo toàn dữ liệu và cache | Quá trình dựng ánh xạ đối chiếu HTML/parent trên đủ 933 trang; không đổi chunk/vector. Kiểm tra truy xuất xác nhận 66 tệp corpus/gold/frozen giữ nguyên hash; 36/36 câu nhiều ý vẫn đủ bộ nguồn. Đổi ánh xạ làm mới cache Streamlit và được ghi vào fingerprint thí nghiệm. | Ánh xạ chỉ dùng tên và quan hệ có căn cứ trong HTML. Đổi corpus/chỉ mục cần chạy lại scripts.build_symbol_map; ánh xạ lỗi thời bị từ chối. |
| Dữ liệu thí nghiệm cũ | Snapshot ba trang/368 đoạn được giữ riêng, dev đã duyệt 12/12 và test 24/24 câu. | Điểm và các biên bản ngày 24–25/11 chỉ áp dụng corpus gốc. Cần bộ câu hỏi mới cho phạm vi mở rộng. |
| Thăm dò corpus mở rộng | Bộ mới 40 câu/12 nhóm API: 12 dev, 28 test; đã chạy đủ 84 bản ghi A/B/C bằng Gemini, 73 HTTP, 0 lỗi dịch vụ. Codex chấm A 16/24, B 18/24, C 18/24; chính sách 4/4 ở cả ba. | Nguồn và điểm do Codex rà soát, human_reviewed=false. Tập có API từng kiểm tra truy xuất và chỉ 8 nhóm API ở phần có đáp án; chưa là benchmark độc lập. |
| Đề xuất bộ khác biệt gốc | Giữ 36 câu/12 sự kiện/8 họ module: 12 dev, 24 test; có nguồn HTML/hash/span/chunk ID, đáp án sự kiện và phiếu duyệt từng câu. Đề xuất 12 ghi chú lịch sử, trong đó 5 bắt buộc cho 10 câu thiếu nguồn trên corpus nền. | Bản đề xuất giữ nhãn trước duyệt: 26 answer, 10 insufficient_evidence; bản chốt và lượt chạy nằm ở snapshot riêng bên dưới. Các sự kiện asyncio từng có câu tương tự; không gọi bộ này là benchmark độc lập. |
| Chốt nguồn và chạy khác biệt phiên bản | Chủ dự án cho phép duyệt/công bố đúng 5 ghi chú cho math.pow, enum.StrEnum, contextlib.chdir, typing.Self, math.cbrt; Codex đối chiếu nguồn và chốt 36 câu answer trong snapshot riêng 80.808 đoạn. Chạy đủ 108 bản ghi dev/test, 103 HTTP, 0 bản ghi lỗi cuối. | Chấp thuận của chủ dự án và đối chiếu nguồn bởi Codex được ghi riêng; chưa có nguồn/đáp án được người chấm độc lập xác nhận. Corpus chung 80.803 đoạn và các gold/frozen cũ giữ nguyên. |
| Kết quả chạy khác biệt phiên bản | Dev có trả lời A/B/C = 11/12, 12/12, 12/12; test = 15/24, 18/24, 16/24. C dùng đúng B cùng lượt. B/C trả lời 5/10 câu cần lịch sử; 9/10 câu đã nhận note cần thiết. | Đây là số có trả lời, không phải độ chính xác. A/B đọc sai random.sample 3.10 và C giữ; C từ chối nhầm sqlite3.threadsafety 3.10. Năm câu hỏi riêng 3.10 về lịch sử đều bị B/C từ chối; math.pow thiếu note trong ngữ cảnh, bốn API mới đã có note nhưng bộ sinh vẫn từ chối. |
| Sửa history_note cho câu 3.10 | Giữ một chỗ cho ghi chú lịch sử hợp lệ của từng API trước nguồn thường/constant; làm rõ New/Changed và nhánh “nếu có”. Trên cùng corpus thử nghiệm, 5/5 câu riêng 3.10 đã trả lời và C giữ cả 5; cả 15 ca 3.10/3.11/so sánh đều trả lời ở B/C. Nguồn lịch sử cần thiết tăng 9/10 → 10/10, bộ nhiều ý giữ 36/36 bộ ID nguồn. | Hồi quy phát triển, một lần chạy, chưa có điểm người chấm độc lập. Không sửa 108 bản ghi cũ. A không lọc vẫn suy luận từ ordinary bản mới ở 4 đối chứng; B lọc nguồn và C chặn đủ 4 đầu vào cố ý sai phạm vi này. |
| Phân biệt lựa chọn và nhiều ý ở C | Đọc “X hay Y” theo nghĩa: phương án đúng có nguồn đã đủ phần lựa chọn; yêu cầu độc lập, từng phiên bản và danh sách đầy đủ vẫn phải được đáp ứng. C giữ B sqlite3.threadsafety 3.10 trả lời “đặt cứng bằng 1”; chặn câu thiếu SQL, thiếu phiên bản, sai nguồn. Lượt cuối đạt 31/32 ca; 9 bản nhiều ý và 5 bản lịch sử được giữ, hai asdict cũ thiếu loại đệ quy bị chặn. | Claim ghép sai “vừa đặt cứng vừa tự đổi theo cấu hình” vẫn lọt; bổ sung prompt chưa làm chấm nội dung ổn định. Chỉ kiểm chứng B đã lưu. Lỗi từ chối cũ không tái hiện ổn định: cả 6 lượt đối chiếu prompt cũ đều giữ câu trả lời đúng. Không suy ra mức cải thiện độ chính xác từ một lần chạy. |
| Kiểm chứng từng mệnh đề | Lượt tiếp theo tách “vừa X vừa Y” rõ chủ thể, chấm riêng từng vế, giữ nguyên applies_to/evidence_ids rồi tổng hợp về claim gốc. Ca từng lọt có vế đặt cứng supported, vế tự cập nhật contradicted; cả claim bị chặn. Cùng 32 đầu vào đạt 32/32, 277/277 kiểm thử đạt. | Phạm vi tự động tách còn hẹp; không tách mù danh sách, phủ định hoặc điều kiện. Vẫn một lần gọi C; không sinh lại B. Hồi quy phát triển, chưa là điểm độc lập. |
| Hồi quy câu nhiều ý 27/11 | Chọn đoạn theo từng vế, ưu tiên cặp tham số/giá trị và đầu định nghĩa, đọc nối cả hai chiều. B lấy đủ bộ ID nguồn ở 36/36 câu dev+test mở rộng; phần test tăng từ 15/24 lên 24/24. Gemini sinh đủ ý cho 9 câu lru_cache, bisect_left, asdict ở B; C cuối giữ cả 9. | Đây là hồi quy trên câu đã dùng sửa lỗi. A vẫn không lọc phiên bản: 15/24 bộ nguồn test, hai ca mất bộ ID so với lượt trước. Độ phủ ID không đồng nhất độ đúng đáp án. |
| Độ đầy đủ asdict | C đọc danh sách kiểu đệ quy từ các đoạn nguồn liền nhau theo từng phiên bản; chặn B cũ thiếu dict ở 3.11 và thiếu dataclass lồng nhau ở 3.10, giữ B so sánh đầy đủ. Hai ca thiếu bị chặn trước lời gọi LLM, ghi rõ missing_requirements. | Quy tắc có phạm vi hẹp: danh sách đệ quy tường minh và các tên kiểu đã nhận diện. Chấm ngữ nghĩa vẫn cần cho các bản không bị quy tắc từ chối; không dùng gold hoặc ID cố định trong mã sản phẩm. |
| Deprecated và hành vi hiện tại | Bổ sung định nghĩa cùng khối deprecated; giữ nguyên nguồn và thêm metadata phạm vi tương lai trong ngữ cảnh. B/C trả lời đúng 3 câu random.sample 3.10/3.11/so sánh theo đối chiếu Codex. Giữ 32/32 hồi quy C, 36/36 bộ nguồn và 282/282 kiểm thử. | 5/6 đối chứng đạt; C vẫn coi đáp án so sánh cũ chỉ nêu cảnh báo tương lai cho 3.10 là đủ ý. A không lọc thiếu nguồn 3.11 ở câu đơn và từ chối. Chưa kiểm chứng tổng quát mọi API deprecated. |
| Điểm đã duyệt 24/11 | Đủ 24 câu và 72 bản ghi; A/B/C đúng lần lượt 6/20, 7/20, 6/20 câu có đáp án. Chủ dự án đã duyệt 17 nhóm tương ứng 23 đầu ra trả lời. | Trang phát lại, báo cáo và slide dùng mốc này; chưa có người chấm độc lập thứ hai. |
| Hồi quy 25/11 | Đủ 24 câu và 72 bản ghi; Codex chấm A/B/C đúng 9/20, 15/20, 12/20. Lỗi dịch vụ lần lượt 7, 5, 8 lượt. | `human_reviewed=false`; tập câu hỏi đã dùng trong phát triển. Giữ nguyên lỗi trong bảng điểm. |
| Gemini | Kiểm chứng ba bản B lưu sẵn × ba lần lặp: 9/9 thành công, 3/9 thành công lần đầu, 6/9 phục hồi sau thử lại; 18 lần gọi API. Trung vị 16,34 giây, lâu nhất 44,85 giây. | Chỉ đo bước C trên mẫu nhỏ trong một khoảng thời gian; chưa đo độ ổn định dài hạn. |
| Cài đặt và kiểm thử | Venv sạch Python 3.11.17 tải từ PyPI: 85/85 thư viện khớp khóa, `pip check` đạt, 136/136 kiểm thử đạt, 0 bỏ qua. | Thực hiện trên cùng máy Windows bằng lệnh trực tiếp; chưa kiểm tra quy trình `setup.ps1`. |
| Kết luận hiện tại theo phiên bản 28/11 | C kiểm tra riêng kết luận trong câu so sánh về nhận đầu vào; cảnh báo/tương lai không thay cho đáp án hiện tại. Ca random.sample cũ bị chặn 3/3 lượt Gemini, giữ 3/3 đáp án đúng. Phát lại offline đạt 43/43, gồm đủ 32 ca hồi quy cũ. | Lượt gốc dừng vì quota ngày 500 yêu cầu: 9 yêu cầu thành công, 1 lỗi 429; hai đối chứng bổ sung đã nghiệm thu riêng ngày 29/11 ở dòng bên dưới. Offline tái dùng đúng phản hồi ngữ nghĩa cũ, không phải phép đo mô hình mới. Bộ kiểm tra từ vựng có phạm vi hẹp; hành vi khác vẫn do bộ chấm ngữ nghĩa xử lý. |
| Nghiệm thu bổ sung ngày 29/11 | Hai đối chứng đạt 2/2 bằng Gemini thật: giữ kết luận hiện tại đầy đủ, chặn đáp án chỉ nhắc cảnh báo tương lai và ghi thiếu cả 3.10/3.11. Ba lần gọi gồm hai thành công và một lỗi 503; chỉ ca lỗi được thử lại trên đúng B/nguồn/prompt/schema. [Biên bản](results/current_behavior_supplement_review_20261128.json). | Lượt hẹn cũ không tự chạy; tiến trình chờ không còn hoạt động khi kiểm tra. Kết quả chạy lại và lỗi 503 lưu riêng, không sửa lượt gốc 28/11 hay các điểm cũ. Nghiệm thu phát triển do Codex kiểm tra, chưa phải điểm độc lập; mã C niêm phong giữ nguyên trong cả hai lượt. |
| Rà soát đáp án gốc và bảng lỗi 28/11 | Codex đối chiếu 108 bản / 36 câu với 43 đoạn được dẫn, không gọi mô hình. Nội dung đúng/đủ A/B/C: 24/36, 25/36, 24/36; đủ chứng minh trong ID của từng claim: 22/36, 23/36, 22/36. C giữ 4 B sai/thiếu ý, chặn đúng 1 B thiếu ý và chặn nhầm 1 B đúng. | Không phải chấm người độc lập hay điểm của mã mới. Không gộp các lượt sửa vào tập gốc. Phát hiện mới gồm bỏ ngoại lệ trong khẳng định mọi ISO 8601 và dẫn thiếu đoạn nối ở sqlite3; các điểm chính thức và phiếu chấm gốc giữ nguyên. |
| Chuẩn bị đối chứng ngoại lệ ISO 8601 ngày 28/11 | 14 cặp / 28 đầu vào B viết tay dùng cùng câu hỏi và nguồn, 14 đối chiếu đoạn nguồn, 14 phiếu chờ duyệt; gồm tái hiện đúng claim/ID nguồn B gốc, câu hỏi hẹp và so sánh 3.10–3.11. 8/8 mẫu chạy đúng trên Python 3.11.17. [Bộ đối chứng](data/iso8601_qualifier_controls_20261128/preview.html) · [Dữ liệu kiểm chứng](data/iso8601_qualifier_controls_20261128/validation.json). | Tại mốc chuẩn bị chưa gọi Gemini hay chạy C; kết quả ngày 29/11 được ghi riêng bên dưới. Nhãn đề xuất chưa được người chấm độc lập duyệt, chưa kích hoạt gold. Runtime chỉ 3.11.17, không suy thành đã chạy 3.10. |
| Sửa C giữ phạm vi ISO 8601 ngày 29/11 | Hướng dẫn giữ lượng từ/điều kiện và kiểm tra hai mẫu chứng minh trên nguồn claim dẫn. Mã cuối đạt 28/28 bằng Gemini thật: giữ 14 đáp án đúng/có phạm vi phù hợp, chặn 14 đáp án sai hoặc quá rộng; 28 lần gọi, 3 nhãn được điều chỉnh bằng nguồn và giữ nhãn ngữ nghĩa gốc. [Biên bản](results/iso8601_qualifier_fix_20261129.json). | Lượt chỉ sửa prompt đạt 25/28 và lượt trung gian giữ riêng; tổng 85 lần gọi phát triển. Kiểm tra nguồn có phạm vi hẹp; câu có miền giới hạn/điều kiện chưa nhận diện được vẫn thuộc bộ chấm ngữ nghĩa. Không đổi B/nguồn/gold/frozen. Hồi quy phát triển, không phải điểm độc lập hoặc phép đo truy xuất. |
| Nhận diện kết luận loại bỏ ngày 29/11 | Shuffle đạt 7/7 ca bằng Gemini, gồm bản so sánh trước đây bị từ chối nhầm; 9/9 tham chiếu và hai đối chứng cảnh báo cũ đạt. C coi đã bị loại bỏ là kết luận hiện tại, vẫn kiểm chứng độ đúng bằng nguồn. [Biên bản](results/removal_coverage_20261129.json). | 23/23 trạng thái đúng nhưng 22/23 đủ tiêu chí: một ca randrange 3.11 có nhãn insufficient thay vì contradicted đề xuất. Tổng 25 lần gọi. Phát lại ISO 28/28 dùng đúng phản hồi cũ, 0 lời gọi mới. Không đổi B/nguồn/gold; hồi quy phát triển, chưa phải điểm độc lập. |
| Chuẩn hóa nhãn ngoại lệ tương lai ngày 29/11 | Bộ randrange/shuffle và cảnh báo cũ đạt 23/23, ca đích cùng B đạt 3/3, ISO gọi mới đạt 28/28: tổng 53/53 lượt C với 55 lần gọi. Hướng dẫn và kiểm tra nguồn phân biệt chuyển đổi từ A sang B với cảnh báo không nêu trạng thái cũ. [Biên bản](results/exception_transition_20261129.json). | Một lần Gemini vẫn chấm insufficient, kiểm tra nguồn điều chỉnh thành contradicted và giữ nhãn gốc. Quy tắc chỉ nhận mẫu hẹp, đúng input/API/phiên bản, không tự chấm supported. Hồi quy phát triển có lặp, không phải 53 câu độc lập; không đổi kết quả cũ/gold/frozen. |
| Kiểm thử nhánh công bố | 421/421 kiểm thử đạt ngày 01/12 từ checkout sạch. Hai trang Streamlit phát lại dữ liệu đã lưu đều mở được. | Chất lượng câu trả lời trên câu hỏi mới cần được đánh giá riêng. |
| Giao diện | Bản giải nén đạt 7 luồng AppTest, tra cứu offline 10 đoạn cho hai phiên bản; Streamlit trả HTTP 200. | Chưa kiểm tra hiển thị bằng trình duyệt trực quan. |
| Gói ứng dụng | ZIP ngày 25/11 gồm 150 tệp, 416,24 MiB; có corpus gốc, chỉ mục và snapshot embedding cố định, không kèm khóa API. | Gói cũ chưa chứa lịch sử hỏi đáp và corpus mới; mã đóng gói hiện loại snapshot phụ, chỉ kèm dữ liệu đang hoạt động. |
| Kết quả đánh giá đã duyệt | Điểm ngày 24/11 và phiếu chấm được công bố theo từng lượt. | Kết quả phát triển sau đó cần chấm độc lập để công bố như một đánh giá mới. |

[Cài mới và khởi động](results/clean_install_20261126.json)

Các mốc kiểm thử ngày 26/11 lần lượt đạt 147 ca sau khi thêm thử lại A/B, 167 ca sau khi thêm lịch sử, 182 ca với thử lại từ lịch sử, 195 ca với bộ lọc và 205 ca với phân trang.

[Mở rộng corpus và kiểm tra dữ liệu thật](results/corpus_expansion_20261126.json). Bộ kiểm thử tại mốc này đạt 215 ca.

[Lượt 28 câu trên corpus mới và điểm Codex](results/expanded28_20261126.md)

[Hồi quy câu nhiều ý và asdict 27/11](results/multifact_20261127.json). Bộ kiểm thử đạt 231 ca. Lượt Gemini ban đầu dùng 30 HTTP, kiểm chứng cuối trên đúng B đã lưu dùng thêm 10; lỗi kết nối trong sandbox lưu riêng, không tính vào các số này. Lượt chấm chỉ bằng prompt vẫn bỏ sót asdict 3.10 và trả ID dẫn nguồn không hợp lệ ở 3.11; kết quả cuối dùng thêm quy tắc đọc danh sách từ nguồn. Giữ nguyên kết quả đóng băng ngày 26/11.

[Ánh xạ ký hiệu và 150 truy vấn nguồn](results/symbol_map_final_20261127.json). Bộ kiểm thử đạt 243 ca. Tập C API mới gồm 24 ký hiệu × 2 phiên bản, tách khỏi 102 truy vấn hồi quy cũ. Không gọi Gemini trong lượt này.

[Bộ câu hỏi khác biệt và phiếu duyệt](data/version_differences_20261127/REVIEW.md) · [Kiểm tra bộ đề](results/version_differences_20261127.json). Bộ kiểm thử đạt 253 ca. Giữ nguyên 72 tệp corpus/gold/frozen. Nguồn New/Changed 3.11 chỉ được đề xuất cho sự kiện lịch sử cụ thể; đáp án sau duyệt lịch sử nằm riêng trong references.jsonl, không trộn vào gold hiện tại.

[Biên bản duyệt và bộ đáp án đã chốt](data/version_differences_approved_20261127/APPROVAL.md) · [Kết quả 108 bản ghi](results/version_differences_run_20261127.json). Bộ kiểm thử đạt 259 ca. Snapshot corpus `data/corpora/version_diff_history_final_20261127`, kết quả đóng băng `results/frozen/version_diff_history_final_20261127/{dev,test}`. Các phiếu chấm đầu ra được lưu riêng cho dev/test; chưa công bố điểm đúng/sai.

[Hồi quy sửa history_note](results/history_answer_fix_20261127.json) · [Bản ghi B/C mới](results/history_answer_fix_runs_20261127.jsonl). Bộ kiểm thử đạt 270 ca. 44 HTTP, 0 lỗi dịch vụ cuối; 7/7 đối chứng B/C từ chối đúng khi thiếu nguồn hoặc vượt phạm vi. Bốn đối chứng A trả lời với nguồn không hợp lệ được giữ riêng, không tính là kiểm tra B/C đạt. Snapshot, nguồn được duyệt và gold của lượt cũ giữ nguyên.

[Hồi quy lựa chọn và nhiều ý](results/choice_coverage_20261127.json). Bộ kiểm thử đạt 270 ca sau khi sửa C. Lượt cuối 31/32 ca, 29 HTTP; toàn bộ các lần thử/probe dùng 128 HTTP, 0 lỗi dịch vụ cuối. Giữ đủ các lượt chưa đạt và 13 đầu vào đối chứng được đánh dấu synthetic; không dùng probe thành công để thay dòng thất bại. C giữ nguyên bản B và nguồn; nguồn/gold/frozen cũ giữ nguyên hash.

[Nghiệm thu ba luồng với Gemini thật và khởi động lại](results/acceptance_ui_20261126.json)

## Lịch sử kiểm chứng và điểm đã duyệt ngày 24/11

- Đã đọc 17 nhóm câu trả lời cùng nguồn cho 23 lượt A/B/C có trả lời. Ngày 24/11, chủ dự án duyệt cả 17 mục. A/B/C lần lượt trả lời đúng 6/20, 7/20, 6/20 câu có đáp án. Bốn lượt cần cân nhắc là test05 A và B, test14 B, test17 A. Phiếu duyệt liên kết từng quyết định với mã lượt trong log. [Phiếu duyệt trong ZIP kết quả](results/test24_gemini_scored_20261124.zip)

- Snapshot test chính thức `6024345a38157f08634537942db4602259e21c2d76a63eda3b1d5f4275e55da3` có 24 câu, seed 2026, một lần lặp. Đã xác minh fingerprint trước và sau khi đo truy xuất offline. A lấy đủ bộ ID nguồn ở 4/20 câu có đáp án và B ở 7/20. Hai cấu hình cùng thiếu nguồn chuẩn ở 13 câu. [Kết quả truy xuất test](results/test24_frozen_retrieval_20261124.json)

- Chủ dự án duyệt lô dev01, dev02 và dev08–12. Đã đồng bộ bộ dev và phiếu đề xuất. Dev12 có hai đoạn thay thế nhau, A và B đều lấy được một đoạn ở hạng 1. Cả hai lô test01–08 và test09–24 đã được duyệt. [Kết quả truy xuất trên dev đã duyệt](results/dev_reviewed_retrieval_20261124.json)

- Chủ dự án đã duyệt dev04 và dev05 sau đối chiếu với tài liệu Python 3.11 và hành vi của Python 3.11.17. Đã đồng bộ hai nhãn ở bộ dev và bản đề xuất, kiểm tra các nguồn đã duyệt theo chính sách phiên bản. [Bộ dev đã duyệt](data/dev.jsonl)

- Câu so sánh dạng “Python 3.10 và 3.12” trước đây đi tới truy xuất với riêng 3.10. Sau sửa, danh sách phiên bản có tiền tố Python được đọc tiếp qua các từ nối. Kiểm thử đường chạy A/B/C xác nhận cả ba dừng trước truy xuất và gọi Gemini khi gặp bản ngoài phạm vi.
- Chạy lại toàn bộ 12 câu dev bằng embedding cục bộ. Chính sách đầu vào và thứ hạng khớp lượt trước cho từng câu. Trong 9 câu tới truy xuất, A đưa vào ngữ cảnh 10/50 lượt đoạn sai phiên bản trên 3 câu, B có 0/50 trên 0 câu. Trang Nhật ký demo hiển thị bảng đếm và đã chạy qua cả 9 lựa chọn bằng AppTest. [Số đếm từng câu](results/dev_version_diagnostics_20261124.json)

- Tái hiện được trường hợp freeze chấp nhận nguồn thường 3.11 cho câu hỏi 3.10 trước khi sửa. Sau sửa, freeze và validate --require-review dùng metadata của corpus để kiểm từng bộ nguồn thay thế, bao gồm độ phủ cả hai bản cho câu so sánh. Khi thẩm định 12 đề xuất dev và 24 đề xuất test với 368 đoạn, mọi bộ ID được đề xuất đều qua kiểm tra phiên bản. Các nhãn dev và test đã được chủ dự án duyệt.
- Báo cáo JSON toàn tập và từng nhóm có bảng ghép kết quả chấm B với quyết định của C. Báo cáo Markdown hiển thị số đếm toàn tập. Test đã kiểm tra trường hợp giữ câu sai, chặn nhầm câu đúng, thiếu điểm người chấm và lỗi ở bước C. Trong 9 bản B có trả lời, C giữ 6 bản đúng, từ chối 1 bản thiếu ý và gặp lỗi ở 2 bản. [Kết quả chính thức](results/test24_metrics_final.md)

- C ghi các phiên bản bị bỏ sót và từ chối bản so sánh thiếu phiên bản ngay cả khi mọi claim đã viết đều được đánh giá supported. B và verdict từng claim vẫn được giữ để phân tích.
- Khi tổng hợp log đóng băng, chương trình đối chiếu hash gold, tập mode và lần lặp theo kế hoạch, marker hoàn thành và cặp B/C trong cùng lần lặp. Snapshot mới có ID bao gồm cả kế hoạch, thời điểm và dữ liệu. Snapshot cũ chỉ có fingerprint trạng thái nên khả năng phân biệt hai lượt có cùng trạng thái bị giới hạn.
- CLI validate hỗ trợ chọn split. Chế độ yêu cầu duyệt từ chối tập đã chọn rỗng và kiểm tra ID nguồn. Trường hợp tập rỗng đã được kiểm tra trước khi đưa lô test đầu tiên vào.
- Trang phát lại dùng log lưu, chạy được khi thiếu API. Script đóng gói nhận tên tệp đầu ra và tránh ghi đè gói cũ.

[Số liệu dev](results/dev_retrieval_scope_fix_20261124.jsonl)

[Kiểm chứng mệnh đề](results/proposition_verification_20261127.json). Bộ kiểm thử đạt 277 ca. Lượt đủ 32 ca đạt 32/32, dùng 29 HTTP; probe 3 ca dùng thêm 3 HTTP, không có lỗi dịch vụ cuối. Giữ nguyên báo cáo 31/32 trước đó và toàn bộ nguồn/gold/frozen.
