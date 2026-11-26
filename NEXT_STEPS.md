# Mốc còn lại trước buổi bảo vệ

Đã hoàn tất ứng dụng, gói ngày 25/11, kiểm tra cài mới ngày 26/11 với 136/136 kiểm thử và 7 luồng giao diện đạt. Đã đo Gemini trên 9 lượt kiểm chứng và chạy hồi quy đủ 24 câu. [Trạng thái và giới hạn hiện tại](PROJECT_STATUS.md) · [Kịch bản trình bày](notes/DIEN_TAP_BAO_VE.md)

Mã hiện tại đã thêm thử lại bước tạo câu trả lời A/B, lịch sử hỏi đáp, thử lại từ lịch sử, bộ lọc và phân trang vượt 500 bản ghi, đạt 205/205 kiểm thử. [Biên bản hồi quy mới nhất](results/history_pagination_20261126.json)

Đã nghiệm thu ba luồng bằng Gemini thật và tiến trình Streamlit khởi động lại: hỏi có nguồn, mở lại lịch sử, lọc/phân trang và thử lại kiểm chứng. Không phát hiện lỗi cần sửa trong các luồng đã chạy; lỗi 503 dùng cho kiểm tra được mô phỏng trong nhật ký riêng. [Biên bản nghiệm thu](results/acceptance_ui_20261126.json)

Tài liệu cập nhật và biên bản cài mới được chốt cùng bản cập nhật Git này. Nếu phát hành lại, tạo ZIP với tên mới để giữ khả năng đối chiếu gói ngày 25/11 bằng SHA256.

| Ưu tiên | Việc còn lại | Phụ thuộc | Nghiệm thu |
|---|---|---|---|
| P0 | Đưa báo cáo thực nghiệm vào hồ sơ theo quy định của khoa. | Mẫu chính thức, thông tin bìa, giảng viên, giới hạn trang và thời lượng trình bày. | Đối chiếu đủ các mục theo yêu cầu và kiểm tra bản xuất cuối. |
| P1 | Nếu dùng điểm hồi quy 25/11 trong hồ sơ, người chấm cần xác nhận trước khi thay bảng điểm và slide. | Phiếu Codex và nguồn của lượt hồi quy. | Giữ riêng điểm đã duyệt 24/11 với điểm hồi quy; không ghép thêm kết quả thử lại Gemini vào bảng 24 câu. |
| P1 | Sinh viên trình bày một lượt có bấm giờ, trả lời phản biện. | Người trình bày và thời lượng thật của buổi bảo vệ. | Tự giải thích được 6/6, 6/20, test05 và giới hạn của một lần chạy. |
