"""Complete the documented SQLite build-mode citation from the supplied spans."""
import re
from urllib.parse import urlsplit

from .evidence import adjacent_passages, chunk_body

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


def sqlite_build_mode_pair(evidence):
    """Find a single pair containing the exact sentence across its boundary."""
    passages = []
    for item in evidence:
        url = urlsplit(item["url"])
        if (item["source_version"] == "3.11" and item["evidence_role"] == "ordinary"
                and url.path == "/3.11/library/sqlite3.html" and url.fragment == "sqlite3.threadsafety"):
            passages.append(item)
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
            match = SQLITE_BUILD_MODE_SENTENCE.search(left + separator + right)
            if match and match.start() < len(left) < match.end():
                matches.append((head["chunk_id"], tail["chunk_id"]))
    return matches[0] if len(matches) == 1 else None


def complete_citations(claims, evidence):
    targets = [claim for claim in claims if claim["applies_to"] == ["3.11"]
               and SQLITE_BUILD_MODE_CLAIM.fullmatch(claim["text"].strip())]
    if not targets or not (pair := sqlite_build_mode_pair(evidence)):
        return {}
    added_by_claim = {}
    for claim in targets:
        cited = set(claim["evidence_ids"])
        if cited.intersection(pair) and not cited.issuperset(pair):
            added = [cid for cid in pair if cid not in cited]
            claim["evidence_ids"] = claim["evidence_ids"] + added
            added_by_claim[claim["claim_id"]] = added
    return added_by_claim
