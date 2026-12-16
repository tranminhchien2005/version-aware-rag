"""Check and complete the no-match branch of supported affix comparisons."""
from __future__ import annotations

import re
from urllib.parse import urlsplit

from ..retrieval.query_terms import affix_source_facets

_CONCRETE_INPUT = re.compile(r"""[`"']|\b(?:đầu vào là|ví dụ với)\b""")
_NO_MATCH = re.compile(
    r"\b(?:không (?:khớp|trùng|bắt đầu|kết thúc|có (?:tiền tố|hậu tố))|ngược lại|"
    r"trường hợp (?:còn lại|khác)|trừ khi|otherwise|does not (?:match|start|end))\b"
)
_UNCHANGED = re.compile(
    r"\b(?:giữ nguyên|không (?:đổi|thay đổi|bị cắt|bị xóa)|unchanged|"
    r"the original|bản sao(?: của)?(?:[^.!?]{0,36}(?:gốc|ban đầu)| nếu không khớp))\b"
)


def _missing_no_match(question, versions, claims):
    facets = affix_source_facets(question)
    if not facets or _CONCRETE_INPUT.search(question.casefold()):
        return
    anchor = next(iter(facets))
    method = re.compile(r"\b" + anchor.split(".")[1] + r"\b")
    for version in versions:
        texts = [claim["text"].casefold() for claim in claims if version in claim["applies_to"]]
        if any(method.search(text) for text in texts) and not any(
            _NO_MATCH.search(text) and _UNCHANGED.search(text) for text in texts
        ):
            yield anchor, version


def affix_no_match_gap(question, versions, claims, _evidence):
    for anchor, version in _missing_no_match(question, versions, claims):
        method = anchor.split(".")[1]
        return {"complete": False, "rule_override": True,
                "reason": f"Bản nháp chưa nêu kết quả của {method}() khi cụm không khớp ở Python {version}."}
    return None


def affix_no_match_completions(question, versions, claims, evidence):
    """Supply the documented result only from the matching API and Python version."""
    additions = []
    for anchor, version in _missing_no_match(question, versions, claims):
        owner, method = anchor.split(".")
        noun = "dữ liệu nhị phân" if owner == "bytes" else "chuỗi"
        side = "tiền tố" if method == "removeprefix" else "hậu tố"
        english_noun = "binary data" if owner == "bytes" else "string"
        source_clause = f"otherwise, return a copy of the original {english_noun}:"
        for item in evidence:
            if (item["evidence_role"] == "ordinary" and item["source_version"] == version
                    and urlsplit(item["url"]).fragment == anchor
                    and source_clause in " ".join(item["text"].casefold().split())):
                additions.append({"text": f"Khi {side} không khớp, `{anchor}()` trả về bản sao của {noun} ban đầu.",
                                  "applies_to": [version], "evidence_ids": [item["chunk_id"]]})
                break
    return additions
