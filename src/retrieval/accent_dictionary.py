"""Restore unambiguous technical phrases before invoking the local language model."""
import re
from collections import defaultdict

from .api_discovery import _VOCABULARY
from .fact_ranking import _TERMS
from .query_terms import _CONCEPT_PHRASES, _DEFINITION_PHRASES, _fold_vietnamese
from .vi_accents import _KEEP, apply_accents, eligible


_PHRASES = """
hàm nào|hàm gì|dùng gì|làm sao|làm thế nào|có cách nào|bằng cách|có thể|tôi muốn
mình muốn|tôi cần|mình cần|muốn biết|muốn lấy|muốn tạo|nhận được|thì dùng|thì gọi
bao nhiêu|như thế nào|ở đâu|khi nào|tất cả|cả hai|một lần|bất kỳ|lần đầu
trình lặp|vòng lặp|đối tượng|giá trị|kiểu dữ liệu|số nguyên|số thực|số phức|số âm
thư mục|đường dẫn|tên tệp|cấu hình|tệp tin|tên hàm|nội dung|bộ đệm|mã nguồn
phần tử|tập dữ liệu|căn bậc hai|bội chung|ước chung|thời gian|vị trí|ký hiệu
khởi tạo|xử lý|kết quả|đầu vào|đầu ra|định dạng|trả lại|lần lượt|theo thứ tự
thiết lập|sử dụng|hiện tại|mặc định|thành phần|điều kiện|đơn vị|thay vì|có sẵn
toàn bộ|ký tự|truy cập|từng phần tử|từ một|tới một|còn lại|tiếp theo|cách lấy
"""
_WORDS = """
tôi mình muốn biết lấy tạo hàm nào gì gọi dùng một những các có không được và hoặc
của thì để từ với theo trong bằng về trên khi thành tại cần vẫn giữ nguyên trả
nếu đã đang phải nhiều nhất hơn là mỗi này đó cho nó như bao gồm sang khác tìm
đếm chọn nhận tính kiểm chương trình chạy nhập đọc ghi thêm xóa mở đổi chuỗi tệp
dãy khớp rỗng lỗi ký đủ hết trước sau chỉ dưới dạng số cách lưu rồi đến tách phần
"""


def lexicon(phrases):
    choices = defaultdict(set)
    for phrase in phrases:
        if re.fullmatch(r"[^\W\d_]+(?: [^\W\d_]+)*", phrase):
            choices[tuple(_fold_vietnamese(phrase).split())].add(tuple(phrase.lower().split()))
    return {key: next(iter(values)) for key, values in choices.items() if len(values) == 1}


_TECH = lexicon(p for source in (_CONCEPT_PHRASES, _DEFINITION_PHRASES, _VOCABULARY, _TERMS)
                for p in source if " " in p)
_LEXICON = {**lexicon(_WORDS.split()), **lexicon(_PHRASES.strip().replace("\n", "|").split("|")), **_TECH}
_MAX = max(map(len, _LEXICON))


def restore_hybrid(text, model, protected=(), diagnostics=None):
    if not eligible(text):
        return text
    spans = list(re.finditer(r"\w+", text))
    tokens = tuple(m[0].lower() for m in spans)
    fixed = {}
    technical = set()
    i = 0
    while i < len(tokens):
        for end in range(min(len(tokens), i + _MAX), i, -1):
            key = tokens[i:end]
            if key not in _LEXICON:
                continue
            if text[spans[i].start():spans[end - 1].end()].lower().split() != list(key):
                continue
            fixed.update(enumerate(_LEXICON[key], i))
            if key in _TECH:
                technical.update(range(i, end))
            i = end
            break
        else:
            i += 1
    unknown = [j for j, token in enumerate(tokens) if j not in fixed and token.isalpha()
               and token not in protected and token not in _KEEP and not spans[j][0].isupper()]
    use_model = len(unknown) * 100 > 15 * len(tokens)
    if diagnostics is not None:
        diagnostics["accent_route"] = "vit5" if use_model else "dictionary"
    prediction = model.restore(text, protected) if use_model else text
    words = re.findall(r"\w+", prediction)
    if len(words) != len(tokens) or _fold_vietnamese(prediction) != _fold_vietnamese(text):
        words = tokens
    elif use_model and prediction != text:
        # Keep contextual choices for ordinary words when a prediction is available.
        fixed = {j: fixed[j] for j in technical}
    result = " ".join(fixed.get(j, w) for j, w in enumerate(words))
    return apply_accents(text, result, protected, technical_positions=technical)
