# Kế hoạch nghiệm thu RAG 3.10 và 3.11 ngày 12/12/2026

**Trạng thái khi lập kế hoạch** — 24 câu đề xuất đang chờ duyệt. [Phiếu đọc gọn](DUYET_NGUON.md) ghi câu, đáp án, từng phiên bản và đoạn minh chứng. [Tệp đầu vào](questions.jsonl) là bộ câu hỏi đề xuất được tạo tự động. Phiếu duyệt nguồn và phiếu chấm kết quả có hai mục đích riêng. Người duyệt đề cần xác nhận câu hỏi rõ nghĩa, đáp án đủ và nguồn chứng minh đúng phiên bản trước khi chạy.

## Kiểm tra nguồn ngày 13/12/2026

Câu 07 đã nêu rõ người dùng gọi `fileinput.input()` và phiên đọc vẫn mở. Đoạn `ch_cd2487905bcd7a73d28f` chứng minh cả hai ý. Giữ nguyên đáp án và các bộ bằng chứng.

Câu 02 giữ bộ hai đoạn và chấp nhận thêm đoạn `ch_caa1c0b8a9919fd31b09` đứng riêng. Mã phiếu mới là `2b4dc2648bd53ed22673e72286888d3c9a61f8adb0dc13403aa8e0b2ef4e6a03`. Đã kiểm tra 266 bộ bằng chứng của 20 câu có đáp án, gồm 100 đoạn thuộc 28 trang. SHA-256 tính lại từ 933 tệp HTML gốc đều khớp manifest.

Đã kiểm tra đầu vào của 24 câu ở cả A, B và C. Câu 21–22 cần hỏi lại, câu 23 ngoài phạm vi. Câu 24 qua bước đầu vào và cần kiểm tra phản hồi cuối khi chạy đầy đủ. Chưa chạy Gemini. Cả 24 câu vẫn chờ người duyệt.

## Bản phần mềm dùng để nghiệm thu

| Thành phần | Lựa chọn đã ghi trước khi đo |
|---|---|
| Mã ứng dụng | `7b464643828656807fa22cf77c332fd28243fe97` |
| Bản đóng gói | `rag_phien_ban_P0_7b46464_20261212.zip` |
| SHA-256 của ZIP | `4deeeb59a6bed5b72337f000a0dbeaabebdb755ec929fe2bab61d9f87d861a9f` |
| Kho chính | 461 trang 3.10 và 472 trang 3.11, tổng 933 trang, 80.803 đoạn, 384 chiều |
| Cấu hình | [config.json](../../../config.json), `api_anchor_context`, `vi_technical_v2`, top-k cơ sở 5 mỗi bản, ngân sách 1.500 hoặc 3.000 token theo tokenizer embedding |
| Mô hình | `gemini-3.5-flash-lite`, tối đa 4.096 token đầu ra, nhiệt độ theo mặc định của dịch vụ |
| Lặp và thứ tự | Một lượt, hạt giống 2026, xáo câu và chọn thứ tự AB hoặc BA cho từng câu |
| Xử lý dịch vụ | Mỗi yêu cầu tối đa 3 lần thử, giới hạn 60 giây mỗi lần và 180 giây tổng theo cấu hình, khoảng cách tối thiểu 5 giây. Giữ mọi lỗi và lần thử lại đã ghi nhận. |
| Đối chiếu | [Biên bản gói](package_acceptance.json) · [Thông tin định danh](protocol.json) |

Gói P0 giữ mã, mô hình và chỉ mục của bản tuần 14. Trường `history_reviews_sha256` trong `data/corpus/chunk_meta.json` được cập nhật cho đúng byte xuống dòng CRLF của danh sách rỗng trong ZIP. Cả 1.055 tệp mà quy trình đánh giá tính mã băm đã khớp bản làm việc. Gói đã giải nén và kiểm tra bằng môi trường Python có sẵn. Các phản hồi trong 7 luồng demo được giả lập. Hồ sơ đánh giá P0 được lưu riêng với gói chạy ứng dụng.

## Phạm vi đề

| Câu | Số câu | Mục tiêu |
|---|---:|---|
| 01–06 | 6 | Hỏi một bản 3.10 |
| 07–12 | 6 | Hỏi một bản 3.11 |
| 13–20 | 8 | Đối chiếu thay đổi thực tế giữa hai bản, bắt buộc nêu đủ hai vế |
| 21–22 | 2 | Hỏi lại khi thiếu hoặc mâu thuẫn phiên bản |
| 23 | 1 | Báo ngoài phạm vi |
| 24 | 1 | Không suy đoán trạng thái tiến trình từ tài liệu tĩnh |

Trong 20 câu cần trả lời, 16 câu nêu tên API và 4 câu mô tả thao tác. Có 36 ý chuẩn. Mỗi câu so sánh có bằng chứng của cả hai bản trong kho chính. Với câu hỏi thuần túy về chữ ký, các đoạn chứa cùng chữ ký đầy đủ của đúng API và phiên bản được coi là nguồn thay thế. Từng bộ ID được liệt kê trước trong `acceptable_evidence_sets`. Các đoạn thuộc cùng một bộ phải cùng xuất hiện trong ngữ cảnh. Các bộ khác nhau là những phương án thay thế.

Đối chiếu 56 tệp câu hỏi và nhật ký trước đây, gồm 235 cách hỏi khác nhau sau chuẩn hóa chữ thường và khoảng trắng. Không trùng nguyên câu, không chung ID nguồn chuẩn hoặc tên mục trong URL nguồn chuẩn ở những tệp đã so. Kiểm tra chuỗi không loại trừ câu đồng nghĩa hoặc API đã xuất hiện ngoài phạm vi các tệp này. Đề có nhiều câu hỏi chữ ký và ít câu mô tả tự do. Không suy rộng thành độ chính xác trên toàn bộ tài liệu Python.

## Cách phân tích đã định trước

1. **So sánh A và B trên cùng câu.** A xếp hạng trên kho chung, B chọn nguồn theo phiên bản. Đếm câu cả hai đúng, chỉ A đúng, chỉ B đúng và cả hai không đạt. Báo riêng 6 câu 3.10, 6 câu 3.11, 8 câu so sánh và 4 câu chính sách. Tách nhóm có và không nêu tên API khi diễn giải.
2. **Kiểm tra C trên đúng nháp B.** Đối chiếu mã lượt B, câu hỏi, nháp và nguồn. Với B có trả lời, chia theo B đúng hoặc sai rồi đếm C giữ, từ chối và lỗi. Tỷ lệ chặn nhầm dùng mẫu số là số B đúng. Tỷ lệ chặn sai thành công dùng mẫu số là số B sai. Không có mẫu thì ghi N/A.
3. **Độ đúng và độ phủ.** Công bố số đúng trên 20 câu cần trả lời và trên số đã trả lời. Độ phủ toàn bộ và hành động đúng dùng mẫu số 24. Lỗi dịch vụ vẫn nằm trong mẫu số đầu cuối. Không ghép các lượt chạy bổ sung vào lượt chính.
4. **Nguồn và phiên bản.** Đếm đủ ID theo bộ nguồn đã khóa. Nếu người chấm tìm được bằng chứng tương đương khác, lưu lý do và báo thêm kết quả xét theo nội dung. Chấm sai phiên bản trên các lượt đã trả lời, độ chính xác trích dẫn trên cặp nhận định–ID và độ đầy đủ trên các nhận định. Thiếu một vế so sánh làm mất điểm đủ ý.
5. **Thời gian và token.** Dùng trung vị, P95 theo hạng gần nhất, tỷ lệ lỗi, token ghi nhận và cờ đầy đủ. C bao gồm chi phí B. Cộng A, B và phần tăng thêm của C khi thống kê lượt gọi thực. Không suy ra tiền khi thiếu đơn giá hoặc thông tin sử dụng.

## Trình tự chốt

Giữ nguyên bản đề, dùng [gold_review](../../../scripts/audit/gold_review.py) tạo bản đã duyệt ở thư mục khác. [evaluate](../../../scripts/evaluate/cli.py) kiểm tra lại nguồn, khóa dữ liệu và chạy từng cặp. Chỉ cấp phiếu đã xáo và ẩn cấu hình cho người chấm. Đối chiếu 24 mã câu và 72 bản ghi trước khi tổng hợp. Khi chưa chấm đủ, giữ N/A cho các chỉ số phụ thuộc phán đoán con người.

Nếu phát hiện lỗi sau khi chạy, giữ nguyên lượt gốc, mô tả nguyên nhân và tách kết quả hồi quy. Các số ngày 24/11 và 11/12 thuộc các thí nghiệm lịch sử.
