"""Find API definition passages from translated concepts and local embeddings."""
from collections import Counter, defaultdict
from math import log1p
import re

from ..verification.evidence import chunk_body
from .query_terms import _fold_vietnamese, _FOLDED, _phrase_pattern


# Domain vocabulary only. API identifiers and candidate IDs come from the index.
_VOCABULARY = {
    "lớn hơn hoặc bằng": "greater than or equal", "nhỏ hơn hoặc bằng": "less than or equal",
    "không âm": "nonnegative", "trung bình điều hòa": "harmonic mean",
    "thường xuyên nhất": "most frequently", "xuất hiện": "occurring",
    "kích thước": "size", "sửa đổi": "modification", "thời điểm": "time",
    "cuối cùng": "last", "ổ đĩa": "drive", "tách": "split", "di chuyển": "move",
    "xóa": "delete", "hoán vị": "permutations", "tổ hợp": "combinations",
    "độ dài": "length", "lặp lại": "repeat", "bản sao": "copy",
    "duyệt hết": "exhausted", "dãy đầu": "first iterable", "dãy": "iterable",
    "đối tượng có thể lặp": "iterable", "xuống dòng": "newline",
    "dấu cách": "spaces", "phần tử": "elements", "chuyển đổi": "convert",
    "thư mục cha": "parent directory", "liên kết tượng trưng": "symbolic link",
}
_TERMS = {k: v for k, (v, _) in _FOLDED.items() if v not in {"function", "method", "option"}}
_TERMS.update({_fold_vietnamese(k): v for k, v in _VOCABULARY.items()})
_PATTERN = _phrase_pattern(_TERMS)
_VI = re.compile(r"\b(?:ham|nao|muon|lam|gi|tim|dung|trong|kiem tra|cach|tao|can|tinh|lay)\b")


def discovery_terms(question):
    folded = _fold_vietnamese(question)
    if not _VI.search(folded):
        return ()
    terms = tuple(dict.fromkeys(_TERMS[m[0]].casefold() for m in _PATTERN.finditer(folded)))
    return terms[:12] if len(terms) >= 2 or any(" " in t for t in terms) else ()


def _words(text):
    return re.findall(r"[a-z0-9]+", text.casefold())


class DefinitionIndex:
    """Sparse term postings for API introductions, separate from examples and notes."""
    def __init__(self, chunks, sections):
        self.postings = defaultdict(list)
        self.intros = {}
        for ids in sections.values():
            lead = min(ids, key=lambda i: (chunks[i].get("parent_start") or 0, i))
            c = chunks[lead]
            # A long signature can occupy the entire first chunk.
            ordered = sorted(ids, key=lambda i: chunks[i].get("parent_start") or 0)
            intro = " ".join(chunk_body(chunks[i]) for i in ordered[:3])
            description = intro.partition("\n\n")[2].strip() or intro
            symbol = c["url"].partition("#")[2].split(".")[-1]
            words = _words(symbol + " " + description[:350])
            self.intros[lead] = " " + " ".join(words) + " "
            for word in sorted(set(words)):
                self.postings[word].append(lead)

    def candidates(self, terms, similarity, allowed, limit=12):
        # Filter before the cutoff. Rarer words and exact phrases distinguish
        # neighboring operations whose vector scores are nearly identical.
        weights = Counter()
        words = {w for term in terms for w in _words(term) if len(w) > 2}
        for word in sorted(words):
            hits = self.postings.get(word, ())
            if not hits:
                continue
            weight = log1p(len(self.intros) / len(hits))
            for i in hits:
                if allowed(i):
                    weights[i] += weight
        if not weights:
            return []
        phrases = [" " + " ".join(_words(t)) + " " for t in terms if " " in t]
        for i in weights:
            weights[i] += 4 * sum(p in self.intros[i] for p in phrases)
        maximum = max(weights.values())
        def score(i):
            return weights[i] / maximum + float(similarity[i])
        return sorted(weights, key=lambda i: (-score(i), i))[:limit]

    def coverage(self, terms, candidates, *, behavior=False):
        """Prefer several concepts together near the start of a definition."""
        words = {w for term in terms for w in _words(term) if len(w) > 2}
        phrases = [" " + " ".join(_words(t)) for t in terms if " " in t]
        ranked = []
        for rank, i in enumerate(candidates):
            intro = self.intros[i]
            tokens = intro.split()
            if not tokens:
                continue
            head = set(tokens[:28])
            body = set(tokens)
            def match(word, pool):
                return word in pool or word + "s" in pool
            covered = sum(match(w, body) for w in words)
            # Permit a compound last word, e.g. "absolute pathname".
            exact = sum(p in intro for p in phrases)
            bonus = 0
            if behavior:
                # Require a second signal beyond a generic operation like "check".
                if "check" in words and (exact or covered >= 2) and re.search(
                        r"\breturns? (?:true|false)\b", " ".join(tokens[:20])):
                    bonus += 5
                if "iterator" in words and "iterator" in head and any(
                        len(w) >= 4 and w != "iterator" and tokens[0].endswith(w) for w in words):
                    bonus += 5
                if exact and (("decode" in words and "deserialize" in head)
                              or ("encode" in words and "serialize" in head)):
                    bonus += 5
            if covered < 2 and not exact and not bonus:
                continue
            early = sum(match(w, head) for w in words)
            symbol = any(len(w) >= 4 and tokens[0].endswith(w) for w in words)
            score = covered + early + 2 * exact + 2 * symbol + bonus
            ranked.append((-score, rank, i))
        return [i for _, _, i in sorted(ranked)]
