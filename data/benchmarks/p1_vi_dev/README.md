# P1.1 · Truy xuất tiếng Việt ngày 13/12/2026

Đã thêm phương án thử nghiệm `vi_hybrid_v2`. Giữ `vi_technical_v2` trong cấu hình ứng dụng. Đợt này chỉ chạy offline.

## Số câu lấy đủ một bộ bằng chứng

Mỗi ô ghi A (tìm chung) rồi B (lọc phiên bản). C dùng lại nguồn B. Đo trên ID thực sự vào ngữ cảnh, với ngân sách 1.500 token cho một phiên bản và 3.000 cho hai phiên bản.

| Bộ câu | Mặc định | Hybrid v1 | Hybrid v2 |
|---|---|---|---|
| [14 câu dev cũ](../vietnamese_hybrid_dev_20261202/questions.jsonl) | 3 và 5 | 7 và 8 | 9 và 11 |
| [24 câu dev mới](questions.jsonl) | 9 và 10 | 9 và 11 | 18 và 21 |
| [24 câu kiểm tra chéo cũ](../vietnamese_holdout_20261202/questions.jsonl) | 2 và 2 | 3 và 3 | 4 và 4 |

Trên dev mới, B tăng từ 1 lên 6/8 câu mô tả hành vi, từ 1 lên 7/8 câu cho biết module và giữ 8/8 câu nêu API. Ba câu v2 còn thiếu nguồn là 01, 04 và 14. Trong 21 câu đạt, 20 câu đã đủ ở năm đoạn đầu. P95 truy xuất của B tăng từ khoảng 50 lên 180 ms và số token ngữ cảnh trung bình tăng từ 1.010 lên 1.285. Đây là một lượt đo sau khi khởi động trên máy phát triển. Token tính theo bộ mã hóa embedding.

Các câu dev mới được tạo tự động, xen kẽ câu có dấu cho 3.10 và không dấu cho 3.11, dùng để phát triển, chưa được người duyệt xác nhận. Vì phiên bản và dấu thay đổi cùng nhau, chưa thể tách ảnh hưởng của từng yếu tố. Mỗi câu dùng một đoạn đại diện. Một đoạn tương đương khác có thể không được tính. Trên bộ kiểm tra chéo lịch sử, 21/24 câu cần nhiều đoạn và B v2 chỉ lấy đủ 1/21, bằng mặc định. Chưa có cơ sở đổi cấu hình triển khai hay suy ra độ chính xác trả lời của Gemini.

## Thay đổi

- Nhận diện khái niệm tiếng Việt bằng cụm từ, hỗ trợ Unicode tổ hợp và câu ASCII có dấu hiệu tiếng Việt. Giữ đường tìm trực tiếp khi có tên API đầy đủ.
- Kết hợp xếp hạng embedding với FTS5 như v1. Giữ một chỗ cho đoạn từ truy vấn ban đầu nếu cùng mục và cùng tài liệu với kết quả kết hợp. Dùng ngân sách còn lại cho đoạn cùng mục, đoạn liền kề có vị trí và mã băm khớp, rồi các kết quả gốc.
- Ở ca Base64, đoạn mô tả mặc định nằm cách phần đầu hàm một đoạn. V1 thiếu đoạn này. V2 lấy đủ ở vị trí 4 cho B. A vẫn thiếu nguồn.

## Chạy lại

Chạy từ thư mục gốc trong môi trường dự án. Chọn một trong ba giá trị `vi_technical_v2`, `vi_hybrid_v1`, `vi_hybrid_v2`. Với bộ kiểm tra chéo cũ, đổi split thành `test`. Đầu ra chứa thứ hạng, ID, thời gian tìm và token theo từng câu khi bật `--profile`.

```powershell
python -m scripts.evaluate retrieval --split dev --questions data/benchmarks/p1_vi_dev/questions.jsonl --allow-draft --query-expansion vi_hybrid_v2 --profile --out p1_dev24.json
```

Nhật ký tại máy phát triển nằm trong `results/experiments/runs/p1_20261213/`. Không đưa nguồn chuẩn vào truy vấn. Giữ riêng các câu đã xem khi tạo bộ đánh giá cuối.
