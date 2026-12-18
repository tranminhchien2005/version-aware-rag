# P1 · Lộ trình mở rộng hệ thống hỏi đáp Python

**Cập nhật ngày 15/12/2026** — P1.1 đã có lựa chọn tìm kiếm nâng cao ở chế độ thử nghiệm. P1.2 đã bổ sung đối chiếu từng ý. P1.3 đã có kho thử nghiệm cục bộ cho ba phiên bản. P1.4 vẫn nằm trong kế hoạch.

| Mốc | Kết quả người dùng nhận được | Dự kiến |
|---|---|---|
| P1.1 | Tìm hàm bằng mô tả tiếng Việt khi chưa biết tên API | Tuần 1–2 |
| P1.2 | Xem căn cứ cho từng ý và lý do hệ thống từ chối | Tuần 3 |
| P1.3 | Hỏi Python 3.12 và so sánh hai phiên bản trong luồng chính | Tuần 4–5 |
| P1.4 | Bản tích hợp đã đo trên đề mới, có thể quay về bản cũ | Tuần 6 |

Giữ kho 3.10–3.11 ở hai mốc đầu để đo riêng tác động của truy xuất và kiểm chứng. Sau đó thêm 3.12 để kiểm tra mức nhiễu do các phiên bản có nội dung gần nhau.

## P1.1 · Tìm API từ mô tả

### Kết quả offline ngày 13/12

Đã chạy ba cấu hình có sẵn trên cùng [14 câu dev](../data/benchmarks/vietnamese_hybrid_dev_20261202/questions.jsonl). Một câu đạt khi ngữ cảnh chứa đủ ít nhất một bộ ID nguồn đề xuất. A tìm chung, B lọc phiên bản, C dùng nguồn của B. Bộ dev chưa được duyệt độc lập. Số liệu chỉ phản ánh truy xuất.

| Cách mở rộng truy vấn | A đủ nguồn | B đủ nguồn |
|---|---:|---:|
| `vi_technical_v2` mặc định | 3/14 | 5/14 |
| `vi_hybrid_v1` kết hợp từ khóa và embedding | 7/14 | 8/14 |
| `vi_hybrid_context_v1` thêm ngữ cảnh từng vế | 7/14 | 8/14 |

Ở B, cả hai biến thể lấy thêm nguồn cho bốn ca suffix, template, sample_sd và unicode nhưng cùng mất ca Base64. Hai biến thể trùng tập câu đạt ở cả A và B. Nhật ký cục bộ nằm trong `results/experiments/runs/p1_20261213/`.

### Công việc và điều kiện nghiệm thu

1. Đối chiếu thứ hạng của ca Base64 ở từng bước để xác định nguồn bị mất khi tìm ứng viên, gộp thứ hạng hay cắt ngữ cảnh. Chuẩn bị 24 câu dev mới gồm 8 câu mô tả hành vi, 8 câu biết module và 8 câu nêu API đối chứng. Có cách diễn đạt có dấu và không dấu.
2. Thử giữ ứng viên tốt từ truy vấn gốc khi bổ sung từ khóa trong [query_terms.py](../src/retrieval/query_terms.py) và [retrieve.py](../src/retrieval/retrieve.py). Khi hai API khó phân biệt, thử hỏi lại. Không lấy tên API từ đáp án để thêm vào truy vấn.
3. Mục tiêu cho B là đạt ít nhất 8/14 trên bộ cũ, khôi phục Base64, tăng ít nhất 3 câu đủ nguồn trên 16 câu mô tả mới so với mặc định và giữ mọi câu đối chứng đã đạt. Báo riêng câu được, câu mất, P95 và token ngữ cảnh. Nếu chưa đạt, giữ biến thể ở chế độ thử nghiệm.

Lệnh tái lập từ thư mục gốc trong môi trường dự án. Đổi tham số mở rộng và tên tệp đầu ra cho từng biến thể.

```powershell
python -m scripts.evaluate retrieval --split dev --questions data/benchmarks/vietnamese_hybrid_dev_20261202/questions.jsonl --allow-draft --query-expansion vi_technical_v2 --out baseline_p1.json
```

## P1.2 · Kiểm chứng và giải thích từng trích dẫn

Ngày 15/12/2026 đã tích hợp đối chiếu từng ý vào kết quả và lịch sử. [Kiểm tra ngoại tuyến](../data/benchmarks/p12_claims_20261215/README.md) giữ 12/12 ca đúng, chặn 12/12 ca lỗi với bộ chấm giả lập. Chưa đo độ chính xác ngữ nghĩa bằng Gemini thật.

Ở P0, 133/133 liên kết hỗ trợ ít nhất một phần nhưng chỉ 85/93 nhận định đủ căn cứ theo kết quả Trần Minh Chiến duyệt theo lô.

1. Mở rộng [ghép đoạn](../src/generation/citation_continuation.py) và [kiểm chứng](../src/verification/verify.py). Khi điều kiện và kết luận bị tách, kiểm tra đoạn liền kề cùng mục, tài liệu và phiên bản trong ngữ cảnh. Chỉ dùng nguồn liên quan trực tiếp. Giữ nguyên nháp B để đo tác động của C.
2. Cho phép mở từng ý trên kết quả và lịch sử để xem đoạn gốc, URL, phiên bản và điều kiện còn thiếu. Phân biệt thiếu nguồn, thiếu ý trả lời và lỗi dịch vụ. Kiểm tra khả năng đọc lịch sử cũ.
3. Tạo 12 ca đúng và 12 biến thể lỗi trên API phát triển khác P0. Bao gồm mất điều kiện, sai phiên bản, thiếu một vế so sánh và dẫn đoạn không liên quan. Mục tiêu là chặn mọi ca gán sai bản, phát hiện ít nhất 10/12 ca lỗi, giữ ít nhất 11/12 ca đúng và không tạo ID ngoài ngữ cảnh.

## P1.3 · Đưa Python 3.12 vào RAG chính

Đợt mở rộng ngày 15/12/2026 bổ sung [kho thư viện chuẩn](../data/corpus/p13_stdlib/README.md) gồm 950 trang, 91.280 đoạn và bộ kiểm tra 36 ca. Kho gốc và kho sáu mô đun vẫn dùng riêng. Điểm chất lượng câu trả lời cần được đánh giá ở P1.4.

Ngày 15/12/2026, [kho thử nghiệm P1.3](../data/corpus/p13_312/README.md) đã qua 24 ca tích hợp với phản hồi mô hình giả lập. Luồng mặc định vẫn dùng chỉ mục gốc. Các bước dưới đây là phạm vi đã đề ra cho bản thử.

1. Thử trước với itertools, json, math, pathlib, statistics và tomllib. Dựng corpus và chỉ mục P1 riêng. Lưu HTML, URL, phiên bản, SHA-256, số trang và số đoạn. Công bố phạm vi sáu module trên giao diện.
2. Đồng bộ [danh sách phiên bản](../src/core/common.py), [quy tắc đầu vào](../src/core/version_policy.py), thu thập, chỉ mục, cấu hình, prompt, kiểm chứng, giao diện, lịch sử và đánh giá. Cho phép hỏi một bản hoặc một trong ba cặp. Với yêu cầu ba bản, đề xuất hỏi lại cặp cần so sánh ở đợt đầu.
3. Chuẩn bị 24 ca tích hợp gồm 6 ca 3.12 đơn, 12 ca so sánh chia đều ba cặp và 6 ca chính sách. Kiểm tra API mới, đổi chữ ký, thiếu tài liệu, xung đột phiên bản và ngoài phạm vi. Không kết luận API chưa tồn tại chỉ vì tìm không thấy.
4. Chỉ bật thử khi B/C không trộn nguồn ngoài phiên bản yêu cầu, mọi ca chính sách đạt, bộ hồi quy cũ vẫn qua và đã thử chuyển về chỉ mục trước.

## P1.4 · Đánh giá và phát hành

- Giữ [P0](../docs/PROJECT_STATUS.md) ở commit `7b46464` làm mốc hồi quy. Tách đề P1 theo họ API khỏi dữ liệu phát triển, khóa trước khi xem kết quả.
- Đề xuất 48 câu mới gồm 16 câu mô tả, 8 câu nêu API, 12 câu so sánh, 6 câu 3.12 đơn và 6 câu chính sách. Mỗi câu thuộc một nhóm chính. Duyệt nguồn trước khi khóa đề.
- Chạy offline trước. Sau khi chọn ứng viên mới chạy A/B/C, dự kiến 144 bản ghi. Giữ nguyên lỗi và từ chối. Xáo phiếu, ẩn cấu hình và ghi rõ cách chấm.
- So sánh P0 và P1 trên cùng câu và phạm vi được cả hai hỗ trợ. Báo riêng 3.12. Đo đủ nguồn, đúng và đủ ý, nhầm phiên bản, trích dẫn, C chặn đúng/chặn nhầm, thời gian, token và lỗi. Kiểm tra cài sạch và khôi phục bản cũ trước khi đổi mặc định.
