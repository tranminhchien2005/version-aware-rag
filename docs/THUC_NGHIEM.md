# Nhật ký thực nghiệm và bàn giao

[Trang chính](../README.md) · [Trạng thái dự án](PROJECT_STATUS.md)

Ở [lượt P1.4 ngày 17/12](../results/experiments/p14_20261217/BAO_CAO.md), Trần Minh Chiến chấm và xác nhận 144 lượt. A đúng 31/48, B và C cùng đúng 37/48. Trần Minh Chiến duyệt hai mốc trước, P0 ngày 13/12 và P1.4 ngày 15/12. Báo cáo phân tích 11 câu C mất điểm và đối chiếu với [P1.4 đã duyệt ngày 15/12](../results/experiments/p14_20261215/BAO_CAO.md). [P0](../results/experiments/p0_20261213/metrics.md) dùng bộ câu hỏi và mẫu số riêng. Các số liệu, tên gói và đường dẫn trong từng mục thuộc về lần chạy được ghi ở đó.

## [P1 · Lộ trình mở rộng](LO_TRINH_P1.md)

P1 tập trung tìm API bằng mô tả tiếng Việt. Xem [tìm API khi chưa biết module](../data/benchmarks/p1_discovery/README.md), [xếp hạng theo từng ý](../data/benchmarks/p1_vi_multi_dev/README.md) và [bản thử vi_hybrid_v2](../data/benchmarks/p1_vi_dev/README.md). Mặc định vẫn là `vi_technical_v2`.

Đã [thử E5 đa ngôn ngữ trên bảy bộ câu](../data/benchmarks/p1_discovery/E5.md). [Xếp hạng lại định nghĩa API](../data/benchmarks/p1_discovery/COVERAGE.md) đạt 77/82 lượt đủ nguồn ở B trên bốn bộ phát triển, nhưng chỉ đạt [2/24 trên bộ chuyển giao mới](../data/benchmarks/p1_transfer_20261213/README.md).

[Bản thử dịch Việt–Anh cục bộ](../data/benchmarks/p1_discovery/TRANSLATION.md) giữ B ở 101/170 trên tám bộ câu, chưa được bật mặc định.

[Ưu tiên đoạn liền kề cùng API](../data/benchmarks/p1_discovery/CONTIGUOUS.md) tăng B từ 101 lên 102/170 và đạt 12/12 câu phát triển nhiều ý. Chế độ này vẫn là tùy chọn.

[Đo khả năng tìm API trước khi chọn đoạn](../data/benchmarks/p1_candidates_20261214/README.md) cho thấy kết hợp có chọn lọc tăng số lượt tìm đúng API trong top 5 từ 22 lên 29/64 trên ba bộ kiểm tra chéo.

[Ghép ứng viên vào ngữ cảnh](../data/benchmarks/p1_candidates_20261214/FUSION.md) tăng B từ 102 lên 103/170 lượt đủ bằng chứng, còn A giảm từ 88 xuống 87/170. Giữ nguyên cấu hình mặc định.

[Xếp hạng lại từng đoạn](../data/benchmarks/p1_candidates_20261214/RERANK.md) giữ đủ 233 cặp đoạn liền kề ở B nhưng chỉ đạt 101/170 lượt đủ bằng chứng. Chưa bật mặc định.

[Cross-Encoder đa ngôn ngữ](../data/benchmarks/p1_candidates_20261214/CROSS_ENCODER.md) đạt 103/170 lượt đủ nguồn ở B, bằng ghép trực tiếp. Trung vị thời gian truy xuất B tăng từ 202 lên 414 ms so với bộ tính điểm thủ công.

[Khôi phục dấu bằng ViT5](../data/benchmarks/p1_candidates_20261214/ACCENTS.md) tăng B từ 102 lên 108/170 so với cấu hình ưu tiên đoạn liền kề. Trên 56 câu đủ điều kiện, trung vị thời gian B tăng từ 126 lên 1.075 ms. Tính năng chưa bật mặc định.

[Kết hợp từ điển với ViT5](../data/benchmarks/p1_candidates_20261214/ACCENTS_HYBRID.md) giảm trung vị thời gian B từ 1.066 xuống 192 ms trên 56 câu đủ điều kiện. Độ phủ B giảm từ 108 xuống 106/170 so với ViT5. Giữ nguyên mặc định.

[Phân tích 82 câu phát triển](../data/benchmarks/p1_candidates_20261214/CONTEXT_TRACE.md) cho thấy ở B kết hợp, ba lượt mất URL đích trước khi xét giới hạn token và một lượt vượt giới hạn.

[Xếp hạng theo hành vi API](../data/benchmarks/p1_candidates_20261214/BEHAVIOR.md) tăng B từ 78 lên 80/82 câu phát triển. Hai câu còn lại đã tìm đúng API nhưng thiếu đoạn thứ ba trong cùng mục tài liệu.

[Lấy mô tả ở đoạn thứ ba của mục API](../data/benchmarks/p1_candidates_20261214/DETAIL.md) tăng B từ 80 lên 82/82 lượt đủ nguồn trên bộ phát triển, A giữ 68/82. Bản thử chưa được đánh giá độc lập và chưa bật mặc định.

[Kiểm tra chuyển giao trên 12 nhu cầu mới](../data/benchmarks/p1_holdout_20261215/README.md) cho thấy B bản thử đạt 0/24 lượt đủ nguồn, mặc định đạt 2/24. Câu hỏi do AI soạn, chưa được duyệt độc lập. Giữ nguyên mặc định.

[Kết luận P1.1 ngày 15/12](../data/benchmarks/p1_sparse_transfer_20261215/README.md) giữ mặc định. Bản thử ưu tiên thuật ngữ hiếm đạt 91/106 lượt B trên bộ phát triển và 5/24 trên bộ mới, ngang bản trước ở bộ mới. [Xem đối chiếu từng câu](../data/benchmarks/p1_sparse_transfer_20261215/DOI_CHIEU.html).

## Nghiệm thu ngày 12/12/2026

Bản ứng dụng `7b46464` dùng 933 trang tài liệu và 80.803 đoạn. Trên Windows, 682 ca kiểm thử chính và 3 ca tích hợp với đủ ba trình thông dịch đều đạt. Gói P0 đã qua 7/7 luồng demo với kho thật và phản hồi Gemini giả lập. [Biên bản kiểm tra gói](../data/benchmarks/final24_20261212/package_acceptance.json)

[Bộ 24 câu P0](../data/benchmarks/final24_20261212/README.md) đã chạy đủ 72 lượt ngày 13/12. Xem [kết quả và cách chấm](PROJECT_STATUS.md). Trang kết quả Streamlit phát lại lượt 24/11. Các kết quả bên dưới ghi theo ngày thực hiện.

## Các mốc đã xác minh trước đó

Ngày **01/12/2026**, bản checkout sạch đạt **421/421 kiểm thử phần mềm** và mở được cả hai trang Streamlit phát lại dữ liệu đã lưu. [Trạng thái dự án](PROJECT_STATUS.md)

Lượt **đánh giá đã duyệt ngày 24/11/2026** có 20 câu đủ đáp án chuẩn. A trả lời đúng **6/20**, B **7/20** và C **6/20**. [Bảng điểm](../results/experiments/test24_metrics_final.md) · [Nhật ký và phiếu chấm](../results/experiments/test24_gemini_scored_20261124.zip)

## Các lần bàn giao tháng 11

Ứng viên ngày **30/11/2026** đã được giải nén và cài bằng `setup.ps1` hai lần trong môi trường Python mới trên cùng máy Windows. Có **85/85 gói đúng khóa**, **356/356 test đạt**, truy xuất offline bằng model đóng gói và HTTP 200 khi khởi động Streamlit. Biên bản ghi SHA-256 của ZIP cùng mã băm của từng tệp mã nguồn ứng viên.

Trạng thái cập nhật ngày **26/11/2026**: đã kiểm tra cài mới từ tệp khóa với **85/85 thư viện khớp phiên bản**, **136/136 kiểm thử đạt**, **7 luồng giao diện đạt** trên bản giải nén và Streamlit trả HTTP 200. [Biên bản cài mới](../results/audits/clean_install_20261126.json) · [Trạng thái đầy đủ](PROJECT_STATUS.md)

Đã nghiệm thu ngày 26/11 trên mã `a716831`: hỏi chế độ C bằng Gemini thật, dừng/khởi động lại Streamlit rồi mở đúng kết quả và nguồn đã lưu, kiểm tra bộ lọc cùng 37 mục lịch sử qua 2 trang. Lượt hỏi thật không phát sinh lỗi dịch vụ; để kiểm tra nút thử lại, một lỗi 503 được mô phỏng trong nhật ký riêng rồi phục hồi bằng Gemini thật, giữ nguyên B. Tổng cộng 3 lần gọi HTTP thật, không phát hiện lỗi cần sửa trong các luồng đã chạy. Thao tác giao diện dùng AppTest; chưa kiểm tra hình ảnh qua trình duyệt. [Biên bản nghiệm thu](../results/audits/acceptance_ui_20261126.json)

Mã nguồn cho thu thập, chia đoạn, embedding, A/B/C, giao diện, nhật ký, đóng băng và đánh giá đã được triển khai. Bản phát hành `release-2026-11-25` ở commit `69e9a30` đã đóng gói và kiểm tra khởi động từ thư mục giải nén.

Corpus đang hoạt động gồm **933 trang HTML**, **80.803 chunk**, chỉ mục **384 chiều**: Python 3.10 có 461 trang, Python 3.11 có 472 trang. Ánh xạ bổ sung từ HTML gốc giúp **102/102** truy vấn API mẫu tìm đúng chủ thể, gồm ba ca trước đây thiếu anchor riêng; tập C API mới đạt **48/48** truy vấn có đủ chữ ký và khối mô tả đầu. Bộ 36 câu nhiều ý vẫn lấy đủ nguồn, không đổi chunk/vector hoặc dữ liệu frozen. Đây là kiểm tra truy xuất offline, chưa phải điểm chất lượng đáp án C API. [Biên bản mở rộng](../results/audits/corpus_expansion_20261126.json) · [Kiểm tra ánh xạ ký hiệu](../results/audits/symbol_map_final_20261127.json)

Bộ gốc **3 trang, 368 chunk** vẫn được giữ nguyên trong snapshot cục bộ và là dữ liệu của các thí nghiệm ngày 24–25/11 cùng gói ngày 25/11. Các bảng điểm cũ không mô tả chất lượng corpus 933 trang.

Bộ dev đã duyệt 12/12 câu. Bộ test đã duyệt 24/24 câu và đã đóng băng cho phép so sánh A/B/C. Đề xuất 100 câu, chia 40/60, là kế hoạch mở rộng. [Trạng thái thực nghiệm](PROJECT_STATUS.md)

Đã tạo thêm bộ **40 câu trên 12 nhóm API** cho corpus 933 trang: 12 dev và 28 test, rà soát nguồn bởi Codex. Lượt Gemini thật chạy đủ 28 câu/84 bản ghi, 73 lần gọi HTTP, không lỗi dịch vụ. Codex chấm nghiêm 24 câu có đáp án: **A 16/24, B 18/24, C 18/24**; bốn câu chính sách đều đúng. Đây là điểm thăm dò chưa được người duyệt độc lập xác nhận, không thay điểm cũ. [Kết quả và lỗi cụ thể](../results/experiments/expanded28_20261126.md) · [Giao thức và bộ dữ liệu mở rộng](../data/benchmarks/expanded_20261126/)

Hồi quy ngày 27/11 đã sửa chọn nguồn theo từng vế, giữ thông tin tham số/giá trị và nối các đoạn bị cắt. B lấy đủ bộ ID nguồn ở **36/36** câu có đáp án của tập mở rộng. Gemini trả lời đủ ý cho **9/9** câu lru_cache, bisect_left, asdict ở B; C cuối giữ cả 9 và chặn hai bản asdict cũ thiếu loại được xử lý đệ quy. Đây là hồi quy trên câu đã dùng phát triển; A còn thiếu nguồn đúng phiên bản và kết quả đóng băng cũ giữ nguyên. [Biên bản hồi quy](../results/audits/multifact_20261127.json) Bộ kiểm thử tại mốc này đạt 231 ca.

Đề xuất gốc gồm **36 câu về 12 sự kiện thay đổi thực giữa 3.10 và 3.11**, chia 12 dev/24 test theo 8 họ module. Mỗi câu có nguồn, đáp án sự kiện và phiếu duyệt; 12 ghi chú New/Changed được chọn để kiểm tra phạm vi lịch sử. Theo corpus nền chưa có lịch sử, 26 câu đủ nguồn và 10 câu thiếu bằng chứng. Bộ đề xuất gốc giữ trạng thái trước duyệt; bản đáp án đã chốt và lượt chạy mới được mô tả bên dưới. [Mở bộ đề và phiếu duyệt gốc](../data/benchmarks/version_differences_20261127/REVIEW.md) · [Kiểm tra dữ liệu](../results/experiments/version_differences_20261127.json)

`data/benchmarks/version_differences_20261127/dev.jsonl` và `test.jsonl` giữ nhãn theo nguồn hợp lệ hiện tại; `references.jsonl` giữ riêng đáp án đề xuất sau duyệt lịch sử. Người duyệt điền `question_reviews.jsonl` và `history_reviews.json` theo hướng dẫn trong REVIEW.md. Lệnh sau kiểm tra hash, nguồn, chia tập và trạng thái phiếu, không công bố ghi chú lịch sử hay chạy Gemini:

```powershell
.\.venv\Scripts\python.exe -m scripts.build.prepare_version_differences validate
```

Thêm `--require-review` để yêu cầu đủ 36 phiếu câu hỏi và 5 ghi chú bắt buộc đã được duyệt với tên/ngày thật. Bảy ghi chú tùy chọn không chặn bước này. Để tạo đề xuất ở mốc mới, dùng `prepare --out data/version_differences_next`; lệnh từ chối ghi đè thư mục đang có và chỉ tái tạo trên snapshot chưa công bố history_note.

Theo chỉ dẫn tiếp theo của chủ dự án, 5 ghi chú bắt buộc đã được chấp thuận công bố trên **snapshot riêng**, và Codex chốt 36 câu có đáp án. Corpus thử nghiệm có **80.808 đoạn**, giữ nguyên 80.803 đoạn/vector nền và thêm 5 history_note; corpus dùng chung và các kết quả cũ giữ nguyên. Biên bản phân biệt rõ chấp thuận của chủ dự án với việc đối chiếu nguồn/chốt đáp án bởi Codex; 36 câu không được gắn nhãn người chấm độc lập. [Nguồn đã duyệt và gold đã chốt](../data/benchmarks/version_differences_approved_20261127/APPROVAL.md)

Đã chạy đủ **108 bản ghi**, tách 12 dev và 24 test, **103 lần gọi HTTP**, không có bản ghi lỗi dịch vụ ở kết quả cuối. Test có trả lời A/B/C lần lượt **15/24, 18/24, 16/24**; đây chưa phải độ chính xác. C dùng đúng bản nháp B cùng lượt. Đã quan sát lỗi đọc deprecated ở random.sample 3.10, C từ chối nhầm câu lựa chọn sqlite3.threadsafety 3.10, và các câu lịch sử chỉ hỏi 3.10 vẫn bị B/C từ chối. [Kết quả và phân tích nguồn](../results/experiments/version_differences_run_20261127.json)

Hồi quy sau sửa history_note giữ nguyên dữ liệu trên: **5/5 câu chỉ hỏi 3.10 đã trả lời ở B/C**, cả **15 ca** gồm 3.11 và so sánh đều có trả lời. Ghi chú lịch sử của API được giữ một chỗ trước các đoạn thường/constant; bộ sinh và C hiểu rõ mốc New/Changed, history_targets và nhánh “nếu có”. Thiếu ghi chú hợp lệ vẫn phải từ chối; nguồn ordinary khác phiên bản vẫn bị B lọc và C chặn. Trên 7 đối chứng B/C đều từ chối đúng; A không lọc vẫn có 4 đối chứng suy luận từ ordinary bản mới. Đây là hồi quy phát triển, chưa phải điểm độc lập. [Biên bản và giới hạn](../results/audits/history_answer_fix_20261127.json) Bộ kiểm thử tại mốc này đạt 270 ca.

C đã được làm rõ cách chấm câu lựa chọn: “X hay Y” về cùng một thuộc tính có thể được trả lời bằng phương án đúng có nguồn, không cần thêm câu phủ định vế kia. Nếu còn yêu cầu độc lập, so sánh phiên bản hoặc liệt kê đầy đủ thì vẫn phải đáp ứng đủ. C hiện giữ bản B sqlite3.threadsafety 3.10 trả lời “đặt cứng bằng 1”, đồng thời chặn khi thiếu truy vấn SQL được hỏi thêm. Lượt cuối đạt **31/32** ca; 9 bản nhiều ý và 5 bản lịch sử vẫn được giữ. Còn lỗi chấm claim ghép sai “vừa đặt cứng vừa tự đổi theo cấu hình”; các lần thêm prompt chưa xử lý ổn định. Đây là kiểm chứng lại B đã lưu, không phải điểm độc lập; giữ nguyên các lượt chưa đạt và snapshot cũ. [Biên bản hồi quy và giới hạn](../results/audits/choice_coverage_20261127.json) Bộ kiểm thử tại mốc này đạt 270 ca.

Bước tiếp theo đã xử lý ca claim ghép còn lọt: C tách cấu trúc rõ chủ thể “vừa X vừa Y”, kiểm chứng riêng từng vế và chỉ giữ claim khi mọi vế supported. Kết quả từng vế nằm trong `verification[].propositions`, đơn vị kiểm chứng nằm ở `verification_units`; B và trích dẫn gốc giữ nguyên. Cùng 32 ca hồi quy đạt **32/32**, bộ kiểm thử đạt **277/277**. Vẫn chỉ một lần gọi C; các cấu trúc khác hoặc phạm vi phủ định/điều kiện chưa rõ được chấm nguyên câu. [Biên bản và giới hạn](../results/audits/proposition_verification_20261127.json)

Đã sửa cách đọc deprecated ở `random.sample`: giữ đoạn định nghĩa hiện tại cùng cảnh báo, đánh dấu phạm vi tương lai mà không sửa nguyên văn nguồn, và tính cả metadata vào ngân sách ngữ cảnh. B/C trả lời đúng 3 câu 3.10/3.11/so sánh; 32/32 ca C cũ, 36/36 bộ nguồn và 282/282 kiểm thử đạt. Đối chứng đạt 5/6: C vẫn có lúc coi câu so sánh cũ chỉ nhắc cảnh báo tương lai cho 3.10 là đủ ý. Các lượt từ chối quá mức và suy diễn thiếu nguồn được lưu riêng, không thay bằng probe thành công. [Biên bản và giới hạn](../results/audits/deprecation_scope_20261127.json)

Ngày 28/11, C bổ sung kiểm tra kết luận hiện tại cho từng phiên bản trong câu so sánh về nhận đầu vào. Đáp án chỉ thuật lại cảnh báo/tương lai không được tính là kết luận; giữ riêng đánh giá ngữ nghĩa ban đầu và danh sách phiên bản còn thiếu. Ca so sánh random.sample cũ bị chặn cả 3 lượt Gemini, 3 đáp án đúng vẫn được giữ. Phát lại offline khớp nguyên system/schema/payload đạt 43/43 ca; đó là phản hồi cũ được đánh dấu offline, không phải lượt Gemini mới. Lượt gốc dừng vì hết hạn mức ngày, để lại 2 đối chứng mới cần gọi thật. [Biên bản và giới hạn](../results/audits/current_behavior_coverage_20261128.json)

Ngày 29/11 đã chạy bổ sung và đối chiếu đủ **2/2 đối chứng bằng Gemini thật**: giữ đáp án kết luận hiện tại cho cả hai phiên bản, từ chối đáp án chỉ nhắc cảnh báo tương lai và ghi thiếu kết luận ở cả 3.10 lẫn 3.11. Tổng 3 lần gọi gồm 2 thành công và 1 lỗi 503; chỉ ca lỗi được thử lại, B/nguồn/prompt/schema giữ nguyên. Lượt hẹn cũ không tự chạy do tiến trình chờ không còn hoạt động; kết quả và lỗi từng lần được lưu riêng, không thay điểm cũ hay kết quả offline. Đây là nghiệm thu phát triển, chưa phải điểm độc lập. [Biên bản hai ca](../results/audits/current_behavior_supplement_review_20261128.json)

Trong lúc chờ hạn mức, đã chuẩn bị thêm 9 câu phát triển và 12 claim đối chứng về deprecated ở randrange/shuffle, có nguồn và phiếu duyệt. Truy xuất offline đủ 9/9 bộ nguồn; tại mốc này chưa gọi mô hình hay kích hoạt gold. Chẩn đoán cũ còn bỏ sót kết luận “đã bị loại bỏ” ở shuffle; chẩn đoán được giữ nguyên, kết quả sửa ngày 29/11 ghi riêng bên dưới. [Biên bản offline](../results/audits/deprecation_transfer_20261128.json)

Đã rà soát theo nguồn toàn bộ 108 bản ghi gốc và tổng hợp lỗi, không gọi Gemini: nội dung đúng/đủ A/B/C là 24/36, 25/36, 24/36; đủ căn cứ ngay trong ID được mỗi claim dẫn là 22/36, 23/36, 22/36. C giữ 4 B sai/thiếu ý, chặn đúng 1 B thiếu ý và chặn nhầm 1 B đúng. Đây là nhận xét Codex trên tập phát triển đã biết, chưa phải điểm độc lập; kết quả sửa sau và điểm chính thức cũ giữ riêng. [Rà soát đáp án](../results/audits/answer_audits/version_differences_20261128/answer_review.html) · [Bảng lỗi A/B/C](../results/audits/answer_audits/version_differences_20261128/error_matrix.html) · [Số liệu và giới hạn](../results/audits/version_diff_review_summary_20261128.json)

Ngày 28/11 đã chuẩn bị 14 cặp / 28 đối chứng cho lỗi khẳng định “mọi ISO 8601” nhưng bỏ ngoại lệ ở date/datetime.fromisoformat, kèm nguồn và 14 phiếu chờ duyệt. Có đối chứng câu hỏi hẹp để tránh bắt liệt kê ngoại lệ không cần thiết; 8 mẫu chạy đúng trên Python 3.11.17. Tại mốc chuẩn bị chưa chạy C/Gemini hay kích hoạt gold, mã niêm phong được giữ nguyên. [Xem từng cặp và nguồn](../data/benchmarks/iso8601_qualifier_controls_20261128/preview.html) · [Dữ liệu kiểm chứng](../data/benchmarks/iso8601_qualifier_controls_20261128/validation.json)

Ngày 29/11 đã sửa C bằng hướng dẫn giữ lượng từ/điều kiện và kiểm tra hẹp trên chính nguồn claim dẫn: định nghĩa nêu ngoại lệ bác bỏ khẳng định nhận mọi dạng; ví dụ thành công chỉ cho phép kết luận thiếu bằng chứng khi suy rộng. Lượt xác nhận mã cuối đạt **28/28** bằng Gemini thật: giữ 14 đáp án đúng/có phạm vi phù hợp, chặn 14 đáp án sai hoặc quá rộng, với 28 lần gọi. Có 3 nhãn Gemini được điều chỉnh bởi kiểm tra nguồn, giữ nguyên đánh giá gốc trong `semantic_verdict`. Chỉ sửa prompt từng đạt 25/28; các lượt trước được lưu riêng, tổng 85 lần gọi trong phát triển. C không đòi liệt kê ngoại lệ cho câu hỏi hẹp; câu có miền đã giới hạn vẫn được chấm ngữ nghĩa. B/nguồn/gold/frozen giữ nguyên, 306/306 kiểm thử đạt. Đây là hồi quy phát triển, chưa phải điểm độc lập hay kiểm tra truy xuất. [Biên bản và giới hạn](../results/audits/iso8601_qualifier_fix_20261129.json)

Đã sửa kiểm tra độ đầy đủ để nhận “đã bị loại bỏ” là kết luận hiện tại; cảnh báo, tương lai, trích dẫn và trường hợp giả định/chưa rõ không được tính tương tự. C vẫn phải kiểm chứng việc loại bỏ bằng nguồn. Shuffle đạt **7/7 ca**, gồm bản so sánh từng bị từ chối nhầm; cả 9 tham chiếu được giữ và hai đối chứng cảnh báo cũ vẫn đạt. Lượt này có 23/23 trạng thái đúng nhưng chỉ **22/23 khớp đủ tiêu chí**: một đối chứng randrange 3.11 bị từ chối đúng với nhãn insufficient thay vì contradicted đề xuất. Tổng 25 lần gọi; phát lại đúng phản hồi ngữ nghĩa cũ cho ISO vẫn 28/28, 0 lời gọi mới. B/nguồn/gold giữ nguyên, 312/312 kiểm thử đạt. Lượt này được giữ nguyên để đối chiếu với bước chuẩn hóa bên dưới. [Biên bản lượt sửa loại bỏ](../results/audits/removal_coverage_20261129.json)

Đã chuẩn hóa nhãn randrange: nguồn cùng phiên bản nêu ngoại lệ sẽ đổi từ ValueError sang TypeError cho đúng đầu vào thì claim hiện gây TypeError là contradicted; chỉ có cảnh báo tương lai không nêu trạng thái cũ vẫn chưa đủ để suy ra ngoại lệ hiện tại. C có hướng dẫn và kiểm tra hẹp trên nguồn claim dẫn, giữ riêng đánh giá ngữ nghĩa gốc khi điều chỉnh. Bộ 23 ca cũ đạt **23/23**, ca từng lệch nhãn đạt **3/3** trên cùng B, ISO gọi mới đạt **28/28**; tổng **53/53 lượt C**, 55 lần gọi và 325/325 kiểm thử phần mềm. Một lần Gemini vẫn trả insufficient và được điều chỉnh bằng nguồn, không sửa kết quả cũ. Đây là hồi quy phát triển có lặp, không phải 53 câu độc lập; nguồn/gold/frozen giữ nguyên. [Biên bản và giới hạn](../results/audits/exception_transition_20261129.json) [Hướng dẫn chấm](HUONG_DAN.md#chấm-điểm-thủ-công)
