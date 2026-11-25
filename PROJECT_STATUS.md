# Trạng thái dự án ngày 24/11/2026

Nền Git là `405ce5a`. Bản làm việc local có các thay đổi sau mốc này. Biên bản bàn giao tháng 10 ghi lại các lần chạy cũ.

| Hạng mục | Đã xác minh | Phần còn mở |
|---|---|---|
| Pipeline | A/B/C, parser dev07 và chính sách độ phủ của C đã chạy qua hồi quy. | Chưa đo độ ổn định qua nhiều lần lặp. |
| Corpus | 3 HTML, 368 đoạn × 384 chiều, 0 history_note chính thức. | Ghi chú tomllib chờ duyệt theo quyết định của chủ dự án. |
| Dev | Đã duyệt 12/12 câu thuộc 4 nhóm. Có 6 câu trả lời, 3 câu thiếu bằng chứng, 2 câu hỏi lại và 1 câu ngoài phạm vi. A và B đều lấy đủ nguồn chuẩn trong top 5 trên 6/6 câu có đáp án. | Độ đúng của câu trả lời sinh cần chấm riêng. |
| Test | Đã chạy 24/24 câu với Gemini thật, đủ 72 bản ghi và 24 cặp B/C khớp bản nháp cùng nguồn. A trả lời 8, B trả lời 9 và C trả lời 6 câu. | Đã chấm 23 đầu ra trong 17 nhóm. Chưa có người chấm độc lập thứ hai. |
| Kiểm thử | 98/98 ca đạt trên Python 3.11.17, 0 ca bỏ qua. Gồm diễn tập từ freeze đến summarize, kiểm tra nguồn sai phiên bản và câu hỏi có phiên bản ngoài phạm vi. | Chưa thử trên máy hội đồng. |
| Demo | Streamlit có giao diện hỏi đáp, demo AST local và trang Nhật ký demo hoạt động offline. Trang kết quả mới phát lại cả 24 câu và 72 bản ghi A/B/C, đã kiểm tra bằng AppTest khi chặn kết nối ra Internet. Ví dụ rglob đã chạy trên Python 3.11.17 và 3.12.14. | Diễn tập trên máy dùng khi bảo vệ. |
| Báo cáo và slide | Có báo cáo thực nghiệm Word 5 trang, kịch bản demo, câu hỏi phản biện và 8 slide bảo vệ, gồm bảng điểm A/B/C và phân tích test05. | Đối chiếu mẫu trình bày của khoa khi có. |

## Thay đổi đã kiểm chứng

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
