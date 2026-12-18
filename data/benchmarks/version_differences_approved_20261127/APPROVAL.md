# Duyệt ghi chú lịch sử và đáp án Python 3.10 và 3.11

Chủ dự án cho phép công bố năm ghi chú, chốt đáp án và chạy A/B/C. Việc đối chiếu nguồn cho 36 câu được thực hiện tự động. Bộ đáp án chưa được người chấm độc lập xác nhận.

## Phạm vi đã chốt

| API | Ghi chú được duyệt | Giới hạn áp dụng |
|---|---|---|
| [math.pow](https://docs.python.org/3.11/library/math.html#math.pow) | Cả hai trường hợp gây ValueError trong Python 3.10. Cả hai trường hợp trả inf thay vì gây ValueError từ Python 3.11. | Mô tả 3.10 không nêu riêng hai trường hợp này. Không lấy điều kiện cả hai đối số hữu hạn để chứng minh trường hợp số mũ -inf; kết luận cũ dựa vào ghi chú lịch sử 3.11 đã được duyệt. |
| [enum.StrEnum](https://docs.python.org/3.11/library/enum.html#enum.StrEnum) | enum.StrEnum chưa có trong thư viện chuẩn Python 3.10. enum.StrEnum được bổ sung trong Python 3.11. | Không suy ra Python 3.10 không thể tự xây enum kết hợp str. StrEnum không tương đương exact str ở mọi vị trí kiểm tra type(x) == str. |
| [contextlib.chdir](https://docs.python.org/3.11/library/contextlib.html#contextlib.chdir) | contextlib.chdir chưa có trong thư viện chuẩn Python 3.10. contextlib.chdir được bổ sung trong Python 3.11. | Ghi chú New chỉ chứng minh mốc có mặt. Cách đổi/khôi phục thư mục cần mô tả thường 3.11; không nói context manager này an toàn cho mọi luồng/async. |
| [typing.Self](https://docs.python.org/3.11/library/typing.html#typing.Self) | typing.Self chưa có trong thư viện chuẩn Python 3.10. typing.Self được bổ sung trong Python 3.11. | Chỉ hỏi module typing của thư viện chuẩn; không phủ nhận typing_extensions có thể cung cấp backport. Không khẳng định runtime tự kiểm tra kiểu. |
| [math.cbrt](https://docs.python.org/3.11/library/math.html#math.cbrt) | math.cbrt chưa có trong thư viện chuẩn Python 3.10. math.cbrt được bổ sung trong Python 3.11. | Không suy ra Python 3.10 không thể tính căn bậc ba bằng cách khác. Ghi chú New không chứng minh các tính chất số học chưa được nêu trong nguồn. |

Các phiên bản trong `history_targets` là 3.10 và 3.11. Ghi chú chỉ áp dụng cho sự kiện lịch sử cụ thể. Mô tả cách dùng ở 3.11 không đủ để chứng minh cách dùng ở 3.10.

## Đáp án và dữ liệu đã đóng băng

Bộ đề gồm 12 câu phát triển và 24 câu kiểm tra về 12 sự kiện thuộc 8 họ mô đun. Cả 36 câu có `expected_action=answer`. Mười câu trước đây thiếu nguồn lịch sử được bổ sung bằng các ghi chú đã duyệt.

- [Bộ phát triển](dev.jsonl) và [bộ kiểm tra](test.jsonl) lưu câu hỏi, đáp án và các mã nguồn dẫn chứng.
- [Biên bản chấp thuận](approval.json) ghi phạm vi chủ dự án duyệt và phương thức đối chiếu nguồn.
- [Quy trình](protocol.json) ghi mã của bộ dữ liệu và nguồn gốc kho tài liệu.

Kho thử nghiệm gồm 80.803 đoạn gốc và 5 ghi chú lịch sử bổ sung, tổng cộng 80.808 đoạn. Kho chính vẫn dùng 80.803 đoạn.

## Cách đọc kết quả

A, B và C dùng chung cấu hình. C kiểm chứng trực tiếp câu trả lời của B. Hai bộ câu hỏi được đóng băng và chạy riêng. Trạng thái `answer` chỉ cho biết hệ thống đã trả lời. Cần chấm riêng nội dung và đối chiếu từng nguồn.
