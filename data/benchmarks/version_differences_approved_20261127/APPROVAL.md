# Duy?t ngu?n l?ch s? v? ch?t ??p ?n Python 3.10 v? 3.11

Ch? d? ?n cho ph?p duy?t v? c?ng b? ??ng 5 ghi ch? ?? ?? xu?t, ch?t ??p ?n v? ch?y A/B/C trong phi?n. Codex ??i chi?u ngu?n v? ch?t 36 c?u; ??y l? ??nh gi? ???c ch? d? ?n cho ph?p, kh?ng ph?i b? gold do ng??i ch?m ??c l?p x?c nh?n.

## Ph?m vi ?? ch?t

| API | Ghi ch? ???c duy?t | Gi?i h?n ?p d?ng |
|---|---|---|
| [math.pow](https://docs.python.org/3.11/library/math.html#math.pow) | Cả hai trường hợp gây ValueError trong Python 3.10. Cả hai trường hợp trả inf thay vì gây ValueError từ Python 3.11. | Mô tả 3.10 không nêu riêng hai trường hợp này. Không lấy điều kiện cả hai đối số hữu hạn để chứng minh trường hợp số mũ -inf; kết luận cũ dựa vào ghi chú lịch sử 3.11 đã được duyệt. |
| [enum.StrEnum](https://docs.python.org/3.11/library/enum.html#enum.StrEnum) | enum.StrEnum chưa có trong thư viện chuẩn Python 3.10. enum.StrEnum được bổ sung trong Python 3.11. | Không suy ra Python 3.10 không thể tự xây enum kết hợp str. StrEnum không tương đương exact str ở mọi vị trí kiểm tra type(x) == str. |
| [contextlib.chdir](https://docs.python.org/3.11/library/contextlib.html#contextlib.chdir) | contextlib.chdir chưa có trong thư viện chuẩn Python 3.10. contextlib.chdir được bổ sung trong Python 3.11. | Ghi chú New chỉ chứng minh mốc có mặt. Cách đổi/khôi phục thư mục cần mô tả thường 3.11; không nói context manager này an toàn cho mọi luồng/async. |
| [typing.Self](https://docs.python.org/3.11/library/typing.html#typing.Self) | typing.Self chưa có trong thư viện chuẩn Python 3.10. typing.Self được bổ sung trong Python 3.11. | Chỉ hỏi module typing của thư viện chuẩn; không phủ nhận typing_extensions có thể cung cấp backport. Không khẳng định runtime tự kiểm tra kiểu. |
| [math.cbrt](https://docs.python.org/3.11/library/math.html#math.cbrt) | math.cbrt chưa có trong thư viện chuẩn Python 3.10. math.cbrt được bổ sung trong Python 3.11. | Không suy ra Python 3.10 không thể tính căn bậc ba bằng cách khác. Ghi chú New không chứng minh các tính chất số học chưa được nêu trong nguồn. |

C?c history_targets l? 3.10 v? 3.11, ch? cho s? ki?n l?ch s? c? th?. N?i dung m? t? c?ch d?ng ? 3.11 kh?ng t? tr? th?nh b?ng ch?ng c?ch d?ng ? 3.10.

## ??p ?n v? snapshot

C? 12 c?u dev v? 24 c?u test, thu?c 12 s? ki?n v? 8 h? module. C? 36 c?u c? expected_action=answer trong snapshot n?y; 10 c?u tr??c ??y thi?u ngu?n l?ch s? ?? ???c ch?t b?ng c?c ghi ch? ???c duy?t.

- [Dev](dev.jsonl) v? [test](test.jsonl) gi? c?u h?i, ??p ?n v? b? ID ngu?n.
- [Bi?n b?n ch?p thu?n](approval.json) t?ch r? ch? d?n ch? d? ?n, ng??i ??i chi?u ngu?n v? ph?m vi duy?t.
- [Protocol](protocol.json) ghi ID snapshot v? ngu?n g?c corpus.

Corpus th? nghi?m ch?a 80.808 ?o?n: gi? nguy?n 80.803 ?o?n/vectors n?n v? th?m ??ng 5 history_note. Corpus ?ang d?ng chung v? c?c k?t qu? c? ???c gi? nguy?n.

## C?ch ??c k?t qu?

A/B/C d?ng c?ng c?u h?nh; C ki?m ch?ng ??ng B c?ng c?u h?i, kh?ng sinh l?i ??p ?n. Dev v? test ???c ??ng b?ng, ch?y v? b?o c?o ri?ng. Tr?ng th?i answer kh?ng ??ng ngh?a ??p ?n ??ng; ?? ??ng v? l?i C c?n ch?m ri?ng theo ngu?n.
