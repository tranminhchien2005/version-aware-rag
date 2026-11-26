# Trạng thái dự án ngày 26/11/2026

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
| Corpus và dev | 3 HTML, 368 đoạn × 384 chiều, 0 history_note chính thức; dev đã duyệt 12/12 câu. | Ghi chú tomllib chờ duyệt; mở rộng nguồn và tập câu hỏi là công việc nghiên cứu tiếp theo. |
| Điểm đã duyệt 24/11 | Đủ 24 câu và 72 bản ghi; A/B/C đúng lần lượt 6/20, 7/20, 6/20 câu có đáp án. Chủ dự án đã duyệt 17 nhóm tương ứng 23 đầu ra trả lời. | Trang phát lại, báo cáo và slide dùng mốc này; chưa có người chấm độc lập thứ hai. |
| Hồi quy 25/11 | Đủ 24 câu và 72 bản ghi; Codex chấm A/B/C đúng 9/20, 15/20, 12/20. Lỗi dịch vụ lần lượt 7, 5, 8 lượt. | `human_reviewed=false`; tập câu hỏi đã dùng trong phát triển. Giữ nguyên lỗi trong bảng điểm. |
| Gemini | Kiểm chứng ba bản B lưu sẵn × ba lần lặp: 9/9 thành công, 3/9 thành công lần đầu, 6/9 phục hồi sau thử lại; 18 lần gọi API. Trung vị 16,34 giây, lâu nhất 44,85 giây. | Chỉ đo bước C trên mẫu nhỏ trong một khoảng thời gian; chưa đo độ ổn định dài hạn. |
| Cài đặt và kiểm thử | Venv sạch Python 3.11.17 tải từ PyPI: 85/85 thư viện khớp khóa, `pip check` đạt, 136/136 kiểm thử đạt, 0 bỏ qua. | Thực hiện trên cùng máy Windows bằng lệnh trực tiếp; chưa kiểm tra quy trình `setup.ps1`. |
| Kiểm thử mã hiện tại | 205/205 kiểm thử đạt: thêm 10 ca phân trang sau mốc 195; đã mở đủ 36 mục thực tế qua 2 trang, không thay đổi nhật ký hay gọi dịch vụ. | Dùng lỗi dịch vụ giả lập để kiểm tra phục hồi; không đo lại độ sẵn sàng Gemini. |
| Giao diện | Bản giải nén đạt 7 luồng AppTest, tra cứu offline 10 đoạn cho hai phiên bản; Streamlit trả HTTP 200. | Chưa kiểm tra hiển thị bằng trình duyệt trực quan. |
| Gói ứng dụng | ZIP ngày 25/11 gồm 150 tệp, 416,24 MiB; có corpus, chỉ mục và snapshot embedding cố định, không kèm khóa API. | Tài liệu và biên bản cài mới ngày 26/11 bổ sung trong repo sau khi tạo gói này. |
| Báo cáo và slide | Có báo cáo thực nghiệm Word 5 trang, kịch bản demo, câu hỏi phản biện và 8 slide bảo vệ, dùng điểm đã duyệt 24/11. | Đối chiếu mẫu trình bày của khoa; muốn dùng điểm hồi quy mới cần người chấm xác nhận riêng. |

[Cài mới và khởi động](results/clean_install_20261126.json) · [Nhật ký 136 kiểm thử](results/clean_install_tests_20261126.txt) · [Hồi quy 24 câu](results/test24_final_20261125_scored.json) · [Đo Gemini](results/gemini_stability_20261125.json) · [Gói ứng dụng](results/release_check_20261125.json)

[Hồi quy thử lại A/B: 147 kiểm thử](results/generation_retry_20261126.json) · [Nhật ký 147 kiểm thử](results/generation_retry_tests_20261126.txt)

[Lịch sử: 167 kiểm thử](results/history_20261126.json) · [Nhật ký 167 kiểm thử](results/history_tests_20261126.txt)

[Thử lại từ lịch sử: 182 kiểm thử](results/history_retry_20261126.json) · [Nhật ký 182 kiểm thử](results/history_retry_tests_20261126.txt)

[Bộ lọc lịch sử: 195 kiểm thử](results/history_filters_20261126.json) · [Nhật ký 195 kiểm thử](results/history_filters_tests_20261126.txt)

[Phân trang lịch sử và hồi quy hiện tại: 205 kiểm thử](results/history_pagination_20261126.json) · [Nhật ký 205 kiểm thử](results/history_pagination_tests_20261126.txt)

[Nghiệm thu ba luồng với Gemini thật và khởi động lại](results/acceptance_ui_20261126.json)

## Lịch sử kiểm chứng và điểm đã duyệt ngày 24/11

- Đã đọc 17 nhóm câu trả lời cùng nguồn cho 23 lượt A/B/C có trả lời. Ngày 24/11, chủ dự án duyệt cả 17 mục. A/B/C lần lượt trả lời đúng 6/20, 7/20, 6/20 câu có đáp án. Bốn lượt cần cân nhắc là test05 A và B, test14 B, test17 A. Phiếu duyệt liên kết từng quyết định với mã lượt trong log. [Phiếu duyệt điểm](notes/PHIEU_DUYET_DIEM_TEST24.md)

- Snapshot test chính thức `6024345a38157f08634537942db4602259e21c2d76a63eda3b1d5f4275e55da3` có 24 câu, seed 2026, một lần lặp. Đã xác minh fingerprint trước và sau khi đo truy xuất offline. A lấy đủ bộ ID nguồn ở 4/20 câu có đáp án và B ở 7/20. Hai cấu hình cùng thiếu nguồn chuẩn ở 13 câu. [Kết quả truy xuất test](results/test24_frozen_retrieval_20261124.json)

- Chủ dự án duyệt lô dev01, dev02 và dev08–12. Đã đồng bộ bộ dev và phiếu đề xuất. Dev12 có hai đoạn thay thế nhau, A và B đều lấy được một đoạn ở hạng 1. Cả hai lô test01–08 và test09–24 đã được duyệt. [Kết quả truy xuất trên dev đã duyệt](results/dev_reviewed_retrieval_20261124.json)

- Chủ dự án đã duyệt dev04 và dev05 sau đối chiếu với tài liệu Python 3.11 và hành vi của Python 3.11.17. Đã đồng bộ hai nhãn ở bộ dev và bản đề xuất, kiểm tra các nguồn đã duyệt theo chính sách phiên bản. [Phiếu đối chiếu](notes/PHIEU_DOI_CHIEU.md)

- Câu so sánh dạng “Python 3.10 và 3.12” trước đây đi tới truy xuất với riêng 3.10. Sau sửa, danh sách phiên bản có tiền tố Python được đọc tiếp qua các từ nối. Kiểm thử đường chạy A/B/C xác nhận cả ba dừng trước truy xuất và gọi Gemini khi gặp bản ngoài phạm vi.
- Chạy lại toàn bộ 12 câu dev bằng embedding cục bộ. Chính sách đầu vào và thứ hạng khớp lượt trước cho từng câu. Trong 9 câu tới truy xuất, A đưa vào ngữ cảnh 10/50 lượt đoạn sai phiên bản trên 3 câu, B có 0/50 trên 0 câu. Trang Nhật ký demo hiển thị bảng đếm và đã chạy qua cả 9 lựa chọn bằng AppTest. [Số đếm từng câu](results/dev_version_diagnostics_20261124.json)

- Tái hiện được trường hợp freeze chấp nhận nguồn thường 3.11 cho câu hỏi 3.10 trước khi sửa. Sau sửa, freeze và validate --require-review dùng metadata của corpus để kiểm từng bộ nguồn thay thế, bao gồm độ phủ cả hai bản cho câu so sánh. Khi thẩm định 12 đề xuất dev và 24 đề xuất test với 368 đoạn, mọi bộ ID được đề xuất đều qua kiểm tra phiên bản. Các nhãn dev và test đã được chủ dự án duyệt.
- Báo cáo JSON toàn tập và từng nhóm có bảng ghép kết quả chấm B với quyết định của C. Báo cáo Markdown hiển thị số đếm toàn tập. Test đã kiểm tra trường hợp giữ câu sai, chặn nhầm câu đúng, thiếu điểm người chấm và lỗi ở bước C. Trong 9 bản B có trả lời, C giữ 6 bản đúng, từ chối 1 bản thiếu ý và gặp lỗi ở 2 bản. [Kết quả chính thức](results/test24_metrics_final.md)

- C ghi các phiên bản bị bỏ sót và từ chối bản so sánh thiếu phiên bản ngay cả khi mọi claim đã viết đều được đánh giá supported. B và verdict từng claim vẫn được giữ để phân tích.
- Khi tổng hợp log đóng băng, chương trình đối chiếu hash gold, tập mode và lần lặp theo kế hoạch, marker hoàn thành và cặp B/C trong cùng lần lặp. Snapshot mới có ID bao gồm cả kế hoạch, thời điểm và dữ liệu. Snapshot cũ chỉ có fingerprint trạng thái nên khả năng phân biệt hai lượt có cùng trạng thái bị giới hạn.
- CLI validate hỗ trợ chọn split. Chế độ yêu cầu duyệt từ chối tập đã chọn rỗng và kiểm tra ID nguồn. Trường hợp tập rỗng đã được kiểm tra trước khi đưa lô test đầu tiên vào.
- Trang phát lại dùng log lưu, chạy được khi thiếu API. Script đóng gói nhận tên tệp đầu ra và tránh ghi đè gói cũ.

[Kết quả bộ kiểm thử](results/software_tests_scope_fix_20261124.json) · [Số liệu dev](results/dev_retrieval_scope_fix_20261124.jsonl) · [Báo cáo giai đoạn](notes/BAO_CAO_NGHIEN_CUU.md) · [Công việc tiếp theo](NEXT_STEPS.md)
