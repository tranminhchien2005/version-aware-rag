# P1.1 · Tìm bằng chứng cho câu hỏi nhiều ý

Ngày 13/12/2026. Phương án thử `vi_hybrid_facts_v1` sử dụng mô hình embedding hiện có và đối chiếu cụm từ trong từng đoạn. Không cần thêm mô hình hoặc dịch vụ. Giữ nguyên cấu hình mặc định.

## Kết quả truy xuất offline

Đếm câu có đủ ít nhất một bộ ID bằng chứng trong ngữ cảnh. A tìm chung, B lọc theo phiên bản và C dùng nguồn của B. Hai cột trước và sau của mỗi chế độ so sánh với `vi_hybrid_v2`. Chưa đánh giá đầu ra Gemini.

| Bộ dữ liệu | A trước | A sau | B trước | B sau |
|---|---:|---:|---:|---:|
| [12 câu nhiều ý mới](questions.jsonl) | 0 | 7 | 2 | 11 |
| [24 câu một đoạn](../p1_vi_dev/questions.jsonl) | 18 | 18 | 21 | 21 |
| [14 câu dev cũ](../vietnamese_hybrid_dev_20261202/questions.jsonl) | 9 | 9 | 11 | 12 |
| [24 câu kiểm tra chéo cũ](../vietnamese_holdout_20261202/questions.jsonl) | 4 | 6 | 4 | 7 |

Đối chiếu từng mã câu cho thấy A và B giữ được tất cả câu đã đủ bộ nguồn trước đó trong bốn bộ trên. Kết quả chỉ phản ánh các ID đã gán. Có thể tồn tại đoạn tương đương khác.

| Phân loại ở B | 12 câu mới trước → sau | 24 câu kiểm tra chéo trước → sau |
|---|---:|---:|
| Không có URL đúng mục và phiên bản | 7 → 0 | 12 → 12 |
| Có ít nhất một URL đúng nhưng thiếu bộ ID | 3 → 1 | 8 → 5 |
| Đủ nguồn | 2 → 11 | 4 → 7 |

Ở câu 12, kết quả ưu tiên `re.split` và có đoạn thuộc `re.findall` nhưng thiếu bộ hai đoạn giải thích kết quả không chồng lấn và kết quả rỗng. Với 21 câu kiểm tra chéo cần nhiều đoạn, B tăng từ 1 lên 4 câu đủ nguồn. Nút thắt còn lại là tìm đúng mục tài liệu khi người hỏi không nêu rõ API.

Trên 12 câu mới, P95 của B tăng từ 168 lên 190 ms và số token ngữ cảnh trung bình từ 1.355 lên 1.432. Trên bộ kiểm tra chéo, P95 tăng từ 321 lên 371 ms. Đây là số đo tham khảo một lượt sau khởi động, có tác vụ khác chạy đồng thời. Token theo bộ mã hóa embedding. Mọi câu đều nằm trong giới hạn 1.500 token cho một phiên bản hoặc 3.000 cho hai phiên bản.

## Phạm vi và giới hạn

Bộ phát triển gồm 12 câu được tạo tự động, mỗi câu có hai ý và một bộ hai đoạn cùng mục. Mười câu cho biết module. Sáu câu dùng Python 3.10, sáu câu dùng 3.11. Bộ này được dùng khi phát triển từ vựng và thuật toán, chưa được người duyệt xác nhận. Bộ kiểm tra chéo đã được xem nhiều lần trong quá trình phát triển. Cần câu mới chưa xem để đánh giá khả năng tổng quát hóa.

## Cách hoạt động

1. [Bộ truy xuất](../../../src/retrieval/retrieve.py) giữ đường tìm cũ cho tên API đầy đủ. Với mô tả nhiều câu, tách tối đa bốn vế và tạo embedding theo vế trong cùng lần mã hóa.
2. [Bộ xếp hạng](../../../src/retrieval/fact_ranking.py) gom ứng viên từ tìm kiếm vector và từ khóa theo phiên bản, URL và đoạn cha. Nếu nhận diện được module, xét thêm các mục API của module. B và C chỉ xét nguồn hợp lệ cho từng bản.
3. Mỗi vế đóng góp điểm từ đoạn phù hợp nhất dựa trên độ tương đồng vector và tỷ lệ cụm từ khớp. Cụm dài có trọng số cao hơn. Chọn đoạn mở đầu và các đoạn hỗ trợ, loại trùng và lấp chỗ còn lại theo thứ hạng ban đầu. Nếu không rõ module và thiếu từ khóa cho một vế, giữ thứ hạng cũ khi cả hai phương án chọn cùng mục đầu tiên.

## Chạy lại từ thư mục gốc

```powershell
foreach ($variant in 'vi_hybrid_v2','vi_hybrid_facts_v1') {
    python -m scripts.evaluate retrieval --split dev --questions data/benchmarks/p1_vi_multi_dev/questions.jsonl --allow-draft --profile --query-expansion $variant --out "multi_$variant.json"
}
```

Đổi đường dẫn cho các bộ khác và dùng `--split test` cho bộ kiểm tra chéo. Kết quả theo mã câu và thời gian tại máy phát triển nằm trong `results/experiments/runs/p1_20261213/`. Tệp `facts_summary.json` ghi các câu tăng và giảm theo từng chế độ.
