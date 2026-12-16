"""Answer narrowly phrased API introduction and removal questions from documentation."""
import re

from .api_compare import compare_api
from ..core.common import VERSIONS
from ..retrieval.symbols import SYMBOL


DOCUMENTATION_MODE = "docs"
_NAME = rf"(?P<quote>`?)(?P<symbol>{SYMBOL.pattern})(?:\s*\(\s*\))?(?P=quote)"
_VI_ACTION = r"(?P<action>thêm|bổ sung|giới thiệu|xuất hiện|có|gỡ(?: bỏ)?|loại bỏ)"
_VI_VERSION = r"(?:(?:phiên bản|bản)(?: Python)?|Python(?: phiên bản)?) nào"
_EN_ACTION = r"(?P<action>added|introduced|removed)"
_QUESTIONS = tuple(re.compile(expression + r"[?.]?", re.IGNORECASE) for expression in (
    rf"(?:API )?{_NAME} (?:(?:đã|được|bị) )*{_VI_ACTION} (?:kể từ |từ |ở |vào |trong )?{_VI_VERSION}",
    rf"(?:In |Since |From )?(?:which|what) (?:Python )?version (?:was|is) {_NAME} {_EN_ACTION}(?: in| from)?",
    rf"(?:In |Since |From )?(?:which|what) (?:Python )?version {_EN_ACTION} {_NAME}",
))
_REMOVALS = {"gỡ", "gỡ bỏ", "loại bỏ", "removed"}
_USAGE = re.compile(
    rf"(?:(?i:trong Python) (?P<version>3\.1[01]),? )?{_NAME} "
    r"(?i:(?:dùng|sử dụng) (?:như thế nào|thế nào|ra sao))\??"
)


def later_addition(question, versions, get_index):
    """Look up a separate, explicit introduction note outside the requested version."""
    older, newer = VERSIONS
    match = _USAGE.fullmatch(" ".join(question.split()))
    if not match or list(versions) != [older] or match["version"] not in (None, older):
        return
    comparison = compare_api(match["symbol"], get_index)
    if comparison["status"] == "added" and comparison["lifecycle"]["version"] == newer:
        return comparison


def lifecycle_question(question):
    body = " ".join(question.split())
    for pattern in _QUESTIONS:
        if match := pattern.fullmatch(body):
            event = "removed" if match["action"].casefold() in _REMOVALS else "added"
            return match["symbol"], event
    return None


def lifecycle_answer(intent, index):
    symbol, event = intent
    comparison = compare_api(symbol, lambda: index)
    if comparison["status"] != event:
        label = "gỡ bỏ" if event == "removed" else "bổ sung"
        scope = "–".join(VERSIONS)
        return {"status": "insufficient_evidence",
                "answer": f"Chưa đủ bằng chứng về mốc {label} {symbol} trong tài liệu Python {scope}."}

    lifecycle = comparison["lifecycle"]
    version = lifecycle["version"]
    excerpts = lifecycle["evidence"]
    ids = list(dict.fromkeys(cid for paragraph in excerpts for cid in paragraph["ids"]))
    by_id = {c["chunk_id"]: c for c in index.chunks if c["chunk_id"] in lifecycle["urls"]}
    phrase = "đã bị gỡ ở" if event == "removed" else "được thêm từ"
    answer = f"{symbol} {phrase} Python {version}."
    return {"status": "answer", "answer": answer, "documentation_excerpts": excerpts,
            "evidence": [by_id[cid] for cid in ids], "retrieved_ids": ids,
            "claims": [{"claim_id": "c1", "text": answer, "applies_to": [version], "evidence_ids": ids}]}
