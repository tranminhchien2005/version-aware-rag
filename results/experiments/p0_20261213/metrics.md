# P0 · Kết quả đánh giá ngày 13/12/2026

AI đề xuất điểm cho 47 lượt có câu trả lời. Trần Minh Chiến xác nhận theo lô trong hội thoại. Trường human_reviewed trong bản nhập biểu thị xác nhận theo lô, không chứng nhận chấm độc lập từng phiếu. 25 lượt còn lại được tính theo trạng thái. Đề xuất gốc, phiếu ẩn cấu hình và nhật ký được giữ riêng.

## So sánh trên cùng 20 câu cần trả lời

| Nhóm | A đúng | B đúng | C đúng |
|---|---:|---:|---:|
| Python 3.10 | 3/6 | 3/6 | 3/6 |
| Python 3.11 | 3/6 | 4/6 | 3/6 |
| So sánh hai bản | 8/8 | 8/8 | 8/8 |
| Tổng | 14/20 | 15/20 | 14/20 |
| Trong đó, nêu tên API | 14/16 | 15/16 | 14/16 |
| Trong đó, mô tả nhu cầu | 0/4 | 0/4 | 0/4 |

A và B cùng đúng 14 câu, chỉ B đúng 1 câu (p0_07), chỉ A đúng 0 câu và cả hai không đạt 5 câu. Cả ba cấu hình xử lý đúng 4/4 câu chính sách mỗi cấu hình. Cùng 24 câu được dùng ba lần, nên 72 lượt có liên quan với nhau.

B trả lời đúng 15 câu. C giữ 14 và gặp lỗi dịch vụ 503 ở p0_07. Trong hai câu B thiếu ý, C từ chối p0_06 (bản nháp thiếu hành vi khi hàng đợi rỗng), còn p0_04 vẫn được giữ. Lỗi dịch vụ được tính riêng với từ chối. Thời gian trung vị A, B, C lần lượt là 4,93 s, 4,81 s và 10,00 s trên 24 lượt mỗi cấu hình.

Cả ba cấu hình đều từ chối p0_02, p0_08 và p0_10. Với p0_04, cả ba nêu đúng hàm và đầu vào nhưng thiếu kết quả True theo ý chuẩn. Nếu chấp nhận theo câu hỏi trực tiếp, mỗi cấu hình tăng một câu đúng, tương ứng 15/20, 16/20 và 15/20. Đây chỉ là phân tích độ nhạy. Bốn câu mô tả là mẫu nhỏ.

Tổng cộng 43/47 câu trả lời đạt, tương ứng 43/60 lượt cần trả lời nếu tính cả 12 từ chối và 1 lỗi. 133/133 liên kết hỗ trợ ít nhất một phần. Có 85/93 nhận định đủ bằng chứng từ chính các đoạn đã dẫn. Tám ý thiếu căn cứ thuộc p0_11 và p0_12.

## Chỉ số chi tiết

N/A: mẫu số bằng 0 hoặc chưa chấm đủ. Đọc cùng số đếm trong JSON.

| Chỉ số | A | B | C |
|---|---|---|---|
| accuracy_gold_answerable | 70.0% (14/20) | 75.0% (15/20) | 70.0% (14/20) |
| accuracy_when_answered | 93.3% (14/15) | 88.2% (15/17) | 93.3% (14/15) |
| coverage_all | 62.5% (15/24) | 70.8% (17/24) | 62.5% (15/24) |
| coverage_gold_answerable | 75.0% (15/20) | 85.0% (17/20) | 75.0% (15/20) |
| version_error_rate | 0.0% (0/15) | 0.0% (0/17) | 0.0% (0/15) |
| citation_precision | 100.0% (42/42) | 100.0% (47/47) | 100.0% (44/44) |
| citation_completeness | 93.3% (28/30) | 90.9% (30/33) | 90.0% (27/30) |
| action_accuracy | 79.2% (19/24) | 87.5% (21/24) | 79.2% (19/24) |
| retrieval_sufficient | 75.0% (15/20) | 80.0% (16/20) | 80.0% (16/20) |
| error_rate | 0.0% (0/24) | 0.0% (0/24) | 4.2% (1/24) |

## Kiểm chứng trên các lượt B đã trả lời

| Người chấm đánh giá B | C giữ câu trả lời | C từ chối do thiếu bằng chứng | C gặp lỗi |
|---|---:|---:|---:|
| B đúng | 14 | 0 | 1 |
| B sai | 1 | 1 | 0 |
| B chưa chấm | 0 | 0 | 0 |

Trong **17** lượt B đã trả lời và đã chấm, C chặn đúng **1** và chặn nhầm **0**.
