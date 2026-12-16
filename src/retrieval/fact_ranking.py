"""Second-stage scoring for Vietnamese questions with several requested facts."""
from collections import defaultdict
import re
import unicodedata
from urllib.parse import urlsplit

from .document_index import QUALIFIED_NAME
from ..verification.evidence import chunk_body
from .query_terms import vietnamese_concepts


# Search concepts are independent of the module and of the expected API.
_TERMS = {
    "trung bình nhân": "geometric mean", "số 0": "zero", "số âm": "negative",
    "gần bằng": "close", "sai số": "tolerance", "thư mục nhà": "home directory",
    "thư mục cha": "parent", "dấu ngã": "tilde", "không chồng lấn": "non-overlapping",
    "rỗng": "empty", "tệp đích": "destination", "siêu dữ liệu": "metadata",
    "dài nhất": "longest", "chỗ thiếu": "missing values", "điền": "filled",
    "mở tệp": "open", "chế độ văn bản": "text mode", "bọc": "wrapped",
    "khôi phục": "reconstituted", "giao thức": "protocol", "phiên bản": "version",
    "trọng số": "weights", "đoạn văn": "paragraph", "dòng": "line",
    "mặc định": "default", "tự động": "automatically", "lặp": "iteration",
    "thất bại": "fails", "kết quả khớp": "matches", "dữ liệu": "data",
    "không mở rộng được": "expansion fails", "đối tượng đọc": "reader object",
    "đối tượng ghi": "writer object", "bỏ qua siêu dữ liệu": "no metadata",
    "không sao chép siêu dữ liệu": "no metadata", "tệp đích đã có": "already exists",
    "tệp đã tồn tại": "already exists", "khớp rỗng": "empty matches",
}
_MODULE = re.compile(r"\b(?:trong|với|voi|module|mô-đun)\s+([a-z_]\w*)\s*[,?]", re.I)
_IDENTIFIER = re.compile(r"\b(?:[a-z]+_\w+|[A-Z][A-Za-z]*Error|NaN)\b")


def fact_terms(part):
    part = unicodedata.normalize("NFC", part)
    phrases = list(vietnamese_concepts(part))
    text = " " + " ".join(re.findall(r"\w+", part.casefold())) + " "
    phrases.extend(word for vi, word in _TERMS.items() if f" {vi} " in text)
    phrases.extend(_IDENTIFIER.findall(part))
    return tuple(dict.fromkeys(phrase.casefold() for phrase in phrases if phrase not in {"function", "method"}))[:12]


class FactIndex:
    def __init__(self, chunks):
        self.sections = defaultdict(list)
        self.modules = defaultdict(set)
        for i, c in enumerate(chunks):
            if c["evidence_role"] != "ordinary" or c.get("atomic_version_note"):
                continue
            if not QUALIFIED_NAME.fullmatch(urlsplit(c["url"]).fragment):
                continue
            key = (c["source_version"], c["url"], c.get("parent_id"))
            self.sections[key].append(i)
            self.modules[c["module"]].add(key)

    def module(self, question):
        found = _MODULE.search(question)
        if found and found[1].lower() in self.modules:
            return found[1].lower()
        return None

    def rerank(self, chunks, candidates, module, terms, scores, allowed):
        # Score the best supporting passage separately for each clause. This
        # avoids adding a score for every paragraph of a long reference page.
        keys = set(self.modules.get(module, ()))
        prior = {}
        for rank, i in enumerate(candidates):
            c = chunks[i]
            key = (c["source_version"], c["url"], c.get("parent_id"))
            if key in self.sections:
                keys.add(key)
                prior.setdefault(key, 1 / (rank + 1))
        ranked = []
        for key in keys:
            ids = [i for i in self.sections[key] if allowed(i)]
            if not ids:
                continue
            bodies = {}
            for i in ids:
                body = chunk_body(chunks[i]).casefold()
                # Keep negation attached: "non-empty matches" must not score
                # as a literal occurrence of "empty matches".
                body = re.sub(r"\bnon-(?=\w)", "non_", body)
                bodies[i] = " " + " ".join(re.findall(r"\w+", body)) + " "
            lead = min(ids, key=lambda i: (chunks[i].get("parent_start") or 0, i))
            value = 0.2 * prior.get(key, 0) + 0.4 * (module is not None and chunks[lead]["module"] == module)
            selected = []
            for column, phrases in enumerate(terms, 1):
                # A multi-word phrase is stronger evidence than an isolated word.
                weights = {phrase.replace("non-", "non_"): len(phrase.replace("-", " ").split())
                           for phrase in phrases}
                total = max(1, sum(weights.values()))

                def relevance(i):
                    matches = sum(w for phrase, w in weights.items() if f" {phrase} " in bodies[i])
                    return float(scores[i, column]) + matches / total

                best, index = max((relevance(i), -i) for i in ids)
                selected.append(-index)
                value += best / len(terms)
            ranked.append((-value, lead, selected))
        if not ranked:
            return []
        _, lead, selected = min(ranked)
        return list(dict.fromkeys([lead, *selected]))
