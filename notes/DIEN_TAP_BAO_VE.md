# Diễn tập bảo vệ Version-Aware RAG

## Bài nói và thao tác trong 7 phút

Thời lượng dưới đây là mục tiêu diễn tập. Trước buổi trình bày, cài môi trường theo README, mở `run_app.cmd`, giữ cửa sổ lệnh mở và truy cập địa chỉ Local URL mà Streamlit in ra. Chuẩn bị sẵn trang **Ket qua thuc nghiem** trong thanh bên và slide. Trang thực nghiệm dùng dữ liệu lưu trong gói. Khi mất mạng, nội dung từng đoạn bằng chứng vẫn đọc được trong ứng dụng.

| Phút | Slide và thao tác | Lời trình bày gợi ý |
|---|---|---|
| 0:00–0:45 | Slide 1–2. Đọc câu hỏi về tomllib. | “Em đang bảo trì một dự án chạy Python 3.10. Nếu em tìm tài liệu về tomllib, kết quả phù hợp về chủ đề có thể lại thuộc Python 3.11. Khi đó em cần biết hướng dẫn áp dụng cho bản nào và câu nào trong tài liệu chứng minh điều ấy.” |
| 0:45–1:35 | Slide 3–4. Chỉ thứ tự A, B, C. | “Em lưu trang Python theo phiên bản rồi chia đoạn, giữ URL và mã đoạn. A tìm trong toàn kho. B lọc các đoạn hợp lệ theo phiên bản trước khi chọn những đoạn gần câu hỏi nhất. C nhận đúng nháp B và nguồn B đã thấy. Nhờ vậy em lần được một thay đổi trong đầu ra về đúng bước xử lý.” |
| 1:35–2:15 | Slide 5. Mở **Nhật ký demo**, chọn dev02 nếu còn thời gian. | “Lọc phiên bản cải thiện một phần truy xuất. Ở dev02, A lấy 5 đoạn tomllib của 3.11 cho câu hỏi 3.10. B lấy 5 đoạn đúng phiên bản nhưng lại nói về asyncio. Thiếu tài liệu đúng chủ đề vẫn là vấn đề.” |
| 2:15–4:15 | Mở **Ket qua thuc nghiem**. Trang chọn sẵn test05. Mở **Đáp án đã duyệt** và **Mã lượt và bằng chứng** ở B và C. | “Câu này hỏi tên ngoại lệ timeout ở cả hai phiên bản. B đưa đoạn 3.11, nhưng không gắn ngoại lệ cũ với 3.10. Mã lượt B trùng mã bản B được C dùng. Nhận định đã viết được verifier đánh giá supported. Quy tắc độ phủ phát hiện thiếu bản 3.10 nên C từ chối. Hội đồng có thể đọc nguyên văn đoạn dẫn ngay tại đây.” |
| 4:15–5:15 | Trên cùng trang chọn test07 rồi quay về slide 6–7. | “Ở test07, B đúng nhưng C lỗi dịch vụ 503. Em tính trường hợp này vào lỗi. B trả lời đúng 7/20 câu có đáp án. C đúng cả 6 câu công bố nhưng cũng chỉ đạt 6/20. Hai mẫu số giải đáp hai câu hỏi khác nhau.” |
| 5:15–6:10 | Slide 8. | “Trong mẫu này, B lấy đủ nguồn chuẩn ở 7/20 câu và A ở 4/20. C chặn được một bản so sánh thiếu ý. Ba trang tài liệu, một lượt chạy và lỗi dịch vụ giới hạn độ khái quát. Ưu tiên mở rộng tiếp là thêm nguồn đúng chủ đề cho cả hai phiên bản rồi đánh giá trên câu hỏi mới.” |
| 6:10–7:00 | Để trang kết quả mở cho phần hỏi đáp. | Mời hội đồng chọn một câu bất kỳ trong danh sách. Chỉ ra câu hỏi, hành động mong đợi, đầu ra A/B/C và căn cứ của điểm. |

## Câu hỏi phản biện

**Vì sao dùng ứng dụng khi ChatGPT trả lời nhanh hơn?** Giá trị đã demo là việc kiểm tra một hướng dẫn có áp dụng cho phiên bản đang bảo trì hay không. Người dùng có thể đọc lại đúng đoạn tài liệu đã cấp cho hệ thống, phiên bản của nó và lý do một câu bị từ chối. Đồ án chưa đo tốc độ hoặc chất lượng so với ChatGPT. So sánh thực nghiệm dùng ba cấu hình A/B/C với cùng bộ câu hỏi.

**Phần nào do sinh viên xây dựng?** Kho tài liệu có snapshot, ID đoạn và phiên bản. Mã truy xuất chọn ứng viên theo chính sách phiên bản. Pipeline nối từng nhận định với nguồn, kế thừa đúng bản B ở bước C và ghi nhật ký để người khác chấm lại. Embedding và Gemini sử dụng mô hình có sẵn. Trong repo, mở `src/retrieve.py`, `src/pipeline.py`, `src/verify.py` và `scripts/evaluate.py` để giải thích từng phần.

**Vì sao đủ nguồn ở 4/20 mà A đúng tới 6/20?** Phép đo truy xuất đếm bộ ID nguồn chuẩn đã duyệt. Một đoạn khác có thể diễn đạt cùng nội dung. Độ đúng cuối cùng được chấm theo câu trả lời và bằng chứng thực tế. Hai phép đo khác cả tiêu chí lẫn đối tượng.

**C có tự chấm chính nó không?** Gemini đưa nhận xét cho từng nhận định của B khi chạy C. Điểm báo cáo đến từ phiếu đối chiếu đáp án và đoạn trích. Codex đề xuất điểm, chủ dự án duyệt 17 nhóm tương ứng 23 lượt trả lời. Chỉ có một người duyệt, nên chưa có số đo độ nhất quán giữa hai giám khảo.

**Nếu tài liệu 3.11 ghi rõ tính năng mới, vì sao hệ thống còn thiếu bằng chứng cho 3.10?** Chính sách cho phép ghi chú lịch sử dùng ngoài phiên bản nguồn sau khi xác nhận sự kiện và phạm vi. Snapshot này có 0 ghi chú được duyệt, nên bản 3.11 chỉ được dùng theo điều kiện hiện có. dev02 minh họa chi phí của chính sách khi kho thiếu nguồn.

**Khi mọi claim đều supported, vì sao C còn từ chối?** Verifier chỉ chấm những ý B đã viết. Một ý mà B bỏ quên sẽ không có claim để chấm. Ở test05, đối chiếu tập phiên bản trong câu hỏi với tập phiên bản được đề cập cho thấy thiếu 3.10.

**Một lần chạy có đủ kết luận B tốt hơn A không?** Có thể báo kết quả quan sát B đúng thêm 1 câu và lấy đủ bộ nguồn ở thêm 3 câu. Để kết luận tổng quát cần thêm họ API, câu hỏi mới, nhiều lần lặp và thêm người chấm. Gói bàn giao giữ câu hỏi, snapshot, nhật ký và phiếu để kiểm lại mẫu đã công bố.

**Nếu Gemini lỗi ngay lúc bảo vệ thì sao?** Mở trang thực nghiệm và nói rõ đây là lượt Gemini đã ghi ngày 24/11. Trang vẫn cho hội đồng tự chọn câu, đối chiếu điểm và xem bằng chứng. Nếu cần minh họa một thao tác trực tiếp, mở **Kiểm tra tương thích** trên trang chính và đổi Python đích cho ví dụ `rglob`. Chức năng quét mã dùng một quy tắc AST riêng, ngoài phép đo A/B/C.

## Khi mang sang máy khác

Giải nén toàn bộ gói trước khi mở ứng dụng. Máy mới cần cài Python và các thư viện một lần theo README. Chỉ mở trang kết quả và Nhật ký demo thì không cần cấu hình khóa Gemini hoặc tải mô hình embedding. Giữ Word, slide và dữ liệu nằm đúng vị trí tương đối của chúng trong gói. Khi diễn tập, ghi thời gian thực tế, câu bị vấp và đối chiếu thời lượng với yêu cầu của khoa.
