"""Term rarity across API definitions. No training data or question labels."""
import re
import unicodedata
from collections import defaultdict
from math import log

from .query_terms import _fold_vietnamese, _phrase_pattern


# Generic vocabulary, kept separate from the baseline expansion rules.
VOCAB = {
    "bộ nhớ": "memory", "bộ đệm": "buffer", "bộ nhớ đệm": "cache",
    "mảng": "array", "danh sách": "list", "tập hợp": "set", "từ điển": "dictionary",
    "thư mục": "directory", "mục": "section", "cấu hình": "configuration", "mặc định": "default",
    "tiền tệ": "currency", "ký hiệu": "symbol", "phiên bản": "version",
    "cài đặt": "install", "đi kèm": "bundled", "thư viện": "library",
    "mã nguồn": "source code", "mô đun": "module", "mô-đun": "module", "nhị phân": "binary",
    "đọc": "read", "ghi": "write", "mở": "open", "đóng": "close",
    "tên đầy đủ": "full name", "địa chỉ": "address", "thư điện tử": "email",
    "máy chủ": "server", "máy khách": "client", "kết nối": "connection",
    "giao thức": "protocol", "mạng": "network", "cổng": "port",
    "tín hiệu": "signal", "nền tảng": "platform", "tiến trình": "process",
    "luồng": "stream", "luồng thực thi": "thread", "hàng đợi": "queue",
    "bất đồng bộ": "asynchronous", "tác vụ": "task", "sự kiện": "event",
    "hết thời gian": "timeout", "chờ đợi": "wait", "hủy": "cancel",
    "thời gian": "time", "số lần": "count", "lặp lại": "repeat",
    "âm thanh": "audio", "kênh": "channel", "khung hình": "frame",
    "tần số": "frequency", "hình ảnh": "image", "màu sắc": "color",
    "bảng mã": "encoding", "mã hóa": "encoding", "định dạng": "format",
    "phát hiện": "detect", "băm": "hash", "độ dài": "length",
    "kích thước": "size", "lỗi": "error", "ngoại lệ": "exception",
    "cảnh báo": "warning", "quyền": "permission", "chế độ": "mode",
    "đồ thị": "graph", "đỉnh": "node", "tô pô": "topological",
    "thứ tự": "order", "kiểu": "type", "đối số": "argument",
    "lớp cơ sở": "base class", "trừu tượng": "abstract", "thuộc tính": "attribute",
    "chú thích": "annotation", "biến": "variable", "môi trường": "environment",
    "kiểm thử": "test", "chạy": "run", "thực thi": "execute", "biên dịch": "compile",
    "toàn cục": "global", "trình thông dịch": "interpreter", "tham chiếu": "reference",
    "cấp phát": "allocate", "cao nhất": "peak", "làm tròn": "round",
    "dòng lệnh": "command line", "tham số": "parameter", "tùy chọn": "option",
}
FOLDED = {_fold_vietnamese(k): v for k, v in VOCAB.items()}
PATTERN = _phrase_pattern(FOLDED)
ACCENTED = _phrase_pattern(VOCAB)


def domain_terms(question):
    text = " ".join(unicodedata.normalize("NFC", question.casefold()).split())
    if text.isascii():
        return [FOLDED[m[0]] for m in PATTERN.finditer(text)]
    return [VOCAB[m[0]] for m in ACCENTED.finditer(text)]


class SparseAPI:
    def __init__(self, definitions, chunks):
        self.definitions = definitions
        self.names = defaultdict(set)
        for i in definitions.intros:
            symbol = chunks[i]["url"].partition("#")[2]
            for word in re.findall("[a-z0-9]+", symbol.casefold()):
                if len(word) >= 3:
                    self.names[word].add(i)

    def rank(self, question, terms, scores, allowed):
        phrases = domain_terms(question)
        # Also recognize literal technical words, including file formats.
        literals = [w for w in re.findall(r"\b[a-z0-9]{3,}\b", question.casefold())
                    if w in self.names and w not in {"python", "ham", "cho", "can", "may", "the"}]
        if not phrases:
            return []
        phrases.extend(terms)
        words = sorted({w for p in phrases for w in p.split() if len(w) >= 3} | set(literals))
        docs = self.definitions
        hits = defaultdict(dict)
        for word in words:
            forms = (word, word + "s")
            names = set().union(*(self.names.get(w, ()) for w in forms))
            ids = names.union(*(docs.postings.get(w, ()) for w in forms))
            weight = log((1 + len(docs.intros)) / (1 + len(ids)))
            for i in ids:
                if allowed(i):
                    hits[i][word] = weight * (1.35 if i in names else 1)
        ranking = []
        for i, matches in hits.items():
            if len(matches) < 2:
                continue
            exact = sum(1 for p in sorted(set(phrases)) if " " in p and f" {p} " in docs.intros[i])
            score = sum(matches.values()) + 3 * exact + 4 * float(scores[i])
            if score >= 12:
                ranking.append((-score, i))
        return [i for _, i in sorted(ranking)[:64]]
