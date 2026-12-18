# P1 · Tìm API khi chưa biết tên hàm và module

Ngày 13/12/2026. Bản thử `vi_discovery_v1` kế thừa [xếp hạng theo từng ý](../p1_vi_multi_dev/README.md). Dùng lại embedding cục bộ, không gọi Gemini. Mặc định ứng dụng vẫn là `vi_technical_v2`.

## Cách đo

Mỗi nhu cầu có hai cách viết cùng ý, cùng phiên bản và nguồn. Dòng đầu có dấu, dòng sau bỏ dấu. Có [16 nhu cầu phát triển](dev.jsonl) và [8 nhu cầu kiểm tra chuyển giao](test.jsonl) với các API khác nhau. Hai nhóm có thể chung module. Cả hai bộ được tạo tự động từ corpus khi đã biết các API đích. Các câu chưa được người duyệt độc lập xác nhận. Tệp test dùng cho kiểm tra kỹ thuật nội bộ, không thay cho đề đánh giá cuối.

Một cách hỏi đạt khi ngữ cảnh có đủ bộ ID đề xuất. Mỗi cách hỏi ở hai bộ này chỉ yêu cầu một đoạn. Chỉ số tìm đúng mục kiểm tra cả URL, phiên bản và phần neo API. Trong lần đo này, ở B số cách hỏi tìm đúng mục bằng số cách hỏi lấy đủ ID trên hai bộ mới. Các đoạn tương đương ngoài bộ ID có thể chưa được tính.

## Kết quả offline

So sánh `vi_hybrid_facts_v1` với `vi_discovery_v1`. A tìm chung, B lọc phiên bản, C dùng lại nguồn của B.

| Bộ câu | A trước | A sau | B trước | B sau |
|---|---:|---:|---:|---:|
| 32 cách hỏi phát triển | 5 | 27 | 10 | 29 |
| 16 cách hỏi chuyển giao | 8 | 10 | 9 | 10 |
| 12 câu nhiều ý | 7 | 7 | 11 | 11 |
| 24 câu một đoạn cũ | 18 | 19 | 21 | 22 |
| 14 câu dev cũ | 9 | 9 | 12 | 12 |
| 24 câu kiểm tra chéo cũ | 6 | 6 | 7 | 7 |

| B theo cách viết | Phát triển trước → sau | Chuyển giao trước → sau |
|---|---:|---:|
| Có dấu | 5/16 → 15/16 | 6/8 → 6/8 |
| Không dấu | 5/16 → 14/16 | 3/8 → 4/8 |
| Đủ nguồn ở cả hai cách viết | 5/16 → 14/16 | 3/8 → 4/8 |

Đối chiếu theo mã câu, không có lượt A hoặc B nào mất bộ ID đã đạt trên sáu bộ. Trên nhóm chuyển giao, B chỉ tăng một cách hỏi không dấu. Hai cách viết của nhu cầu tạo UUID và kiểm tra tệp thông thường đều chưa lấy được ID đích. Bộ kiểm tra chéo cũ vẫn chỉ đạt 7/24 ở B. Giữ phương án này ở chế độ thử nghiệm.

Ở nhóm chuyển giao, P95 của B tăng từ 169 lên 219 ms và số token ngữ cảnh trung bình từ 1.379 lên 1.406. Đây là một lượt đo sau khởi động, chưa tính thời gian dựng chỉ mục. Token dùng bộ mã hóa embedding. Mọi truy vấn đều nằm trong ngân sách của cấu hình.

## Thuật toán

[Chỉ mục định nghĩa](../../../src/retrieval/api_discovery.py) lấy tên cuối của API và phần giới thiệu ngắn từ tối đa ba đoạn đầu cùng phiên bản, URL và đoạn cha. Chỉ xét các mục API có tên đầy đủ. Các gợi ý trong câu được chuyển thành khái niệm tiếng Anh bằng từ điển dùng chung cho hai cách viết. Điểm xếp hạng kết hợp độ hiếm của từ, cụm khớp chính xác và độ tương đồng vector. Ứng viên phải có từ chung, vì thế phạm vi từ điển vẫn ảnh hưởng đến kết quả.

Với câu một ý, tối đa hai vị trí đầu dành cho ứng viên định nghĩa. Với câu nhiều ý, ứng viên được đưa vào bước xếp hạng theo từng vế. B và C lọc phiên bản trước khi giới hạn danh sách. Các đường tìm đã nhận diện tên API hay module được giữ nguyên. Đáp án, URL và ID chuẩn chỉ dùng để đánh giá sau truy xuất.

## Chạy lại

Từ thư mục gốc, dùng môi trường Python của dự án.

```powershell
foreach ($split in 'dev','test') {
    foreach ($variant in 'vi_hybrid_facts_v1','vi_discovery_v1') {
        python -m scripts.evaluate retrieval --profile --split $split --questions "data/benchmarks/p1_discovery/$split.jsonl" --allow-draft --query-expansion $variant --out "${split}_$variant.json"
    }
}
```

Với `--profile`, xem `first_source_url_rank` để biết vị trí đầu tiên có URL chuẩn, `first_complete_rank` để biết hạng lấy đủ bộ ID và `any_source_url_at_delivered_context` để xem tổng theo cấu hình. Nhật ký máy phát triển nằm tại `results/experiments/runs/p1_20261213/discovery_summary.json`.
