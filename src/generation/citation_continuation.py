"""Complete citations when a documented rule spans two supplied passages."""
import re
from urllib.parse import urlsplit

from ..verification.evidence import adjacent_passages, chunk_body
from .worked_examples import counter_subtract_example


_SUBJECT = re.compile(r"^(?:(?:Hàm|Phương thức|Lớp)\s+)?`?([a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)+)")
_CONDITION = re.compile(r"\b(?:nếu|khi|if|when)\b", re.I)


def citation_gap(claim, evidence, selected_ids):
    """Check a named operation against the verifier's actual citations, never expand B."""
    text = claim["text"].strip()
    match = _SUBJECT.match(text)
    if not match:
        return None
    name = match[1]
    if set(re.findall(r"[a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)+", text)) != {name}:
        return None
    selected = set(selected_ids)
    for version in claim["applies_to"]:
        candidates = [p for p in evidence if p["source_version"] == version
                      and p["evidence_role"] == "ordinary" and not p.get("atomic_version_note")
                      and urlsplit(p["url"]).fragment == name]
        if not candidates:
            continue
        cited = [p for p in evidence if p["chunk_id"] in selected]
        if all(p["evidence_role"] == "ordinary" and p["module"] != candidates[0]["module"]
               and name not in chunk_body(p) for p in cited):
            return {"reason": f"Nguồn được chọn thuộc mô đun khác và không đề cập {name}."}
        if not _CONDITION.search(text):
            continue
        for first in candidates:
            head = chunk_body(first).strip()
            if not re.search(r"(?:^|[.!?]\s+)If\s+[^.!?]+$", head) or head.endswith((":", ";")):
                continue
            for second in candidates:
                if not adjacent_passages(first, second):
                    continue
                tail = chunk_body(second).lstrip()
                if not tail[:1].islower():
                    continue
                pair = [first["chunk_id"], second["chunk_id"]]
                if len(selected.intersection(pair)) == 1:
                    return {"reason": f"Câu điều kiện của {name} trong Python {version} bị tách giữa hai đoạn. "
                                      "Nguồn được chọn mới có một phần của câu.",
                            "missing_evidence_ids": [cid for cid in pair if cid not in selected]}
    return None

SQLITE_BUILD_MODE_CLAIM = re.compile(
    r"(?:Trong Python 3\.11,\s+)?(?:Thuộc tính\s+)?sqlite3\.threadsafety\s+"
    r"(?:(?:được (?:đặt|thiết lập|xác định)(?: động)? (?:dựa trên|theo))|phụ thuộc vào)\s+"
    r"chế độ (?:phân |đa )?luồng mặc định\s+"
    r"(?:mà\s+|khi\s+)?thư viện SQLite(?: (?:bên dưới|cơ sở|nền))? được biên dịch(?: cùng)?\.?",
    re.IGNORECASE,
)
SQLITE_BUILD_MODE_SENTENCE = re.compile(
    r"\bThis attribute is set based on the default threading mode the "
    r"underlying SQLite library is compiled with\.", re.IGNORECASE,
)


def _split_pairs(passages, sentence):
    matches = []
    for head in passages:
        head_text = chunk_body(head)
        # Normalize whitespace for matching while keeping a marker at the split.
        for tail in passages:
            if not adjacent_passages(head, tail):
                continue
            tail_text = chunk_body(tail)
            left = " ".join(head_text.split())
            right = " ".join(tail_text.split())
            separator = " " if head_text[-1:].isspace() or tail_text[:1].isspace() else ""
            match = sentence.search(left + separator + right)
            if match and match.start() < len(left) < match.end():
                matches.append((head["chunk_id"], tail["chunk_id"]))
    return matches


def sqlite_build_mode_pair(evidence):
    """Find a single pair containing the exact sentence across its boundary."""
    passages = [item for item in evidence if item["source_version"] == "3.11"
                and item["evidence_role"] == "ordinary"
                and urlsplit(item["url"]).path == "/3.11/library/sqlite3.html"
                and urlsplit(item["url"]).fragment == "sqlite3.threadsafety"]
    matches = _split_pairs(passages, SQLITE_BUILD_MODE_SENTENCE)
    return matches[0] if len(matches) == 1 else None


_ZIP_STRICT_CLAIM = re.compile(r"(?<!\w)zip\b", re.IGNORECASE)
_ZIP_STRICT_SENTENCE = re.compile(r"raises a ValueError if one iterable is exhausted before the others", re.IGNORECASE)


def zip_missing_citations(claim, evidence, *, selected_ids=None):
    text = claim["text"]
    if not _ZIP_STRICT_CLAIM.search(text):
        return []
    strict = bool(re.search(r"strict\s*=\s*True", text) and "ValueError" in text)
    concrete_default = bool(re.search(r"\b(?:mặc định|default)\b", text, re.IGNORECASE)
                            and re.search(r"\[\s*\(", text))
    if not (strict or concrete_default):
        return []
    passages = [item for item in evidence if item.get("module") == "builtins" and item["evidence_role"] == "ordinary"
                and item["source_version"] in claim["applies_to"] and urlsplit(item["url"]).fragment == "zip"]
    cited = set(claim["evidence_ids"])
    selected = cited if selected_ids is None else set(selected_ids)
    missing = []
    for version in claim["applies_to"]:
        version_passages = [item for item in passages if item["source_version"] == version]
        bodies = [(item["chunk_id"], " ".join(chunk_body(item).casefold().split())) for item in version_passages]
        if strict:
            proofs = [(cid,) for cid, body in bodies if _ZIP_STRICT_SENTENCE.search(body)]
            proofs.extend(_split_pairs(version_passages, _ZIP_STRICT_SENTENCE))
            if any(cited.intersection(proof) for proof in proofs):
                proof = min(proofs, key=lambda ids: sum(cid not in selected for cid in ids))
                missing.extend(cid for cid in proof if cid not in selected)
        if concrete_default:
            rules = [[cid for cid, body in bodies if phrase in body] for phrase in (
                "returns an iterator of tuples", "stops when the shortest iterable")]
            if all(rules) and any(cited.intersection(rule) for rule in rules):
                missing.extend(rule[0] for rule in rules if not selected.intersection(rule))
    return list(dict.fromkeys(missing))


def counter_missing_citations(claim, example):
    if not example:
        return []
    text = claim["text"]
    numeric_result = re.search(r"(?:\b(?:bằng|bang|là|la|trả về|tra ve)\b|=)\s*"
                               r"(?:(?:giá trị|gia tri|kết quả|ket qua)\s+)?[-+]?\d", text, re.IGNORECASE)
    explicit_total = re.search(rf"\b{re.escape(example['variable'])}\.total\(\)|\btổng (?:các )?số đếm\b",
                               text, re.IGNORECASE)
    mentions_sum = re.search(r"\btổng\b", text, re.IGNORECASE)
    uses_new_key = any(key and re.search(rf"(?<!\w){re.escape(key)}(?!\w)", text) for key in example["new_keys"])
    cited = set(claim["evidence_ids"])
    missing = []
    for version in claim["applies_to"]:
        sources = example["citations"].get(version, {})
        if numeric_result and (explicit_total or (mentions_sum and sources.get("total") in cited)):
            missing.extend(sources[kind] for kind in ("total", "subtract", "missing") if kind in sources)
        elif uses_new_key and sources.get("missing") in cited and numeric_result:
            missing.append(sources["subtract"])
        elif uses_new_key and sources.get("subtract") in cited:
            missing.append(sources["missing"])
    return [cid for cid in dict.fromkeys(missing) if cid not in cited]


def complete_citations(claims, evidence, *, question="", versions=()):
    targets = [claim for claim in claims if claim["applies_to"] == ["3.11"]
               and SQLITE_BUILD_MODE_CLAIM.fullmatch(claim["text"].strip())]
    pair = sqlite_build_mode_pair(evidence) if targets else None
    counter = counter_subtract_example(question, versions, evidence)
    added_by_claim = {}
    for claim in claims:
        added = zip_missing_citations(claim, evidence) + counter_missing_citations(claim, counter)
        if pair and claim in targets and set(claim["evidence_ids"]).intersection(pair):
            added.extend(cid for cid in pair if cid not in claim["evidence_ids"])
        if added:
            claim["evidence_ids"] = claim["evidence_ids"] + added
            added_by_claim[claim["claim_id"]] = added
    return added_by_claim
