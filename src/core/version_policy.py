"""Input policy is identical before A, B and C; it is not a gain of B."""
from __future__ import annotations

import re
from urllib.parse import urlsplit

from .common import DataError, PILOT_VERSIONS, VERSIONS

# A trailing full stop is punctuation; a dot followed by a word character
# continues a dotted name or number (e.g. 3.11.module or 3.11.4.2).
VERSION_END = r"(?!\.?\w)"
VERSION_RE = re.compile(r"(?<![\w.])(3\.10|3\.11)(?:\.\d+)?" + VERSION_END)
VERSION_NUMBER = r"(\d+\.\d+)(?:\.\d+)?" + VERSION_END
EXPLICIT_VERSION_RE = re.compile(
    r"(?:\bpython\s*(?:v(?:ersion)?\s*)?|\bphiên\s+bản\s+|\bversions?\s+)" + VERSION_NUMBER, re.IGNORECASE)
NEXT_VERSION_RE = re.compile(
    r"\s*(?:,\s*(?:(?:and|or|và|hoặc)\s+)?|[/–-]|\b(?:vs\.?|versus|and|or|to|và|với|hoặc|đến)\s+)"
    r"\s*" + VERSION_NUMBER, re.IGNORECASE)


def prepare(question, requested_versions, mode, *, pilot=False):
    if mode not in ("A", "B", "C"):
        raise DataError("mode phải là A, B hoặc C")
    if not isinstance(question, str) or not question.strip():
        return {"status": "clarify", "message": "Bạn muốn hỏi nội dung gì?", "versions": []}
    if len(question) > 6000:
        raise DataError("Câu hỏi quá dài (tối đa 6000 ký tự)")
    if not isinstance(requested_versions, list) or any(not isinstance(v, str) for v in requested_versions):
        raise DataError("requested_versions phải là danh sách chuỗi")
    selected = sorted(set(requested_versions))
    # Technical questions often contain decimals (TOML 1.0, sqrt(2.0)).
    # Recognize unsupported versions only when explicitly marked as versions.
    mentioned_set = set(VERSION_RE.findall(question))
    if pilot and re.search(r"(?<![\w.])3\.12(?:\.\d+)?" + VERSION_END, question):
        mentioned_set.add("3.12")
    for first in EXPLICIT_VERSION_RE.finditer(question):
        mentioned_set.add(first.group(1))
        end = first.end()
        while following := NEXT_VERSION_RE.match(question, end):
            mentioned_set.add(following.group(1))
            end = following.end()
    mentioned = sorted(mentioned_set)
    if pilot:
        if any(v not in PILOT_VERSIONS for v in selected + mentioned):
            return dict(status="out_of_scope", message="Kho thử nghiệm chỉ có Python 3.10, 3.11 và 3.12.", versions=selected)
        if len(selected) > 2 or len(mentioned) > 2:
            return dict(status="clarify", message="Bạn muốn so sánh cặp phiên bản nào trong ba bản?", versions=selected)
        if selected and mentioned and selected != mentioned:
            return dict(status="clarify", message="Phiên bản trong câu hỏi khác lựa chọn. Bạn muốn dùng bản nào?", versions=selected)
        if not selected and not mentioned:
            return dict(status="clarify", message="Bạn muốn hỏi Python 3.10, 3.11 hay 3.12?", versions=[])
        return dict(status="ready", message="", versions=selected or mentioned)
    if any(v not in VERSIONS for v in selected + mentioned):
        return {"status": "out_of_scope", "message": "Hiện chỉ hỗ trợ tài liệu Python 3.10 và 3.11.", "versions": selected}
    if mentioned and selected and mentioned != selected:
        return {"status": "clarify", "message": "Phiên bản trong câu hỏi khác lựa chọn. Hãy xác nhận lại phiên bản hoặc chọn so sánh hai bản.", "versions": selected}
    versions = selected or mentioned
    if not versions:
        return {"status": "clarify", "message": "Bạn đang hỏi Python 3.10 hay 3.11?", "versions": []}
    return {"status": "ready", "message": "", "versions": versions}


def valid_source_url(url, version):
    try:
        parsed = urlsplit(url)
        return (parsed.scheme == "https" and parsed.hostname == "docs.python.org"
                and parsed.port in (None, 443) and not parsed.username and not parsed.password
                and parsed.path.startswith("/" + version + "/"))
    except (TypeError, ValueError):
        return False


def validate_chunk(chunk):
    required = ("chunk_id", "source_id", "source_version", "module", "section", "url", "evidence_role", "text")
    if any(not isinstance(chunk.get(k), str) or not chunk[k].strip() for k in required):
        raise DataError("Chunk thiếu metadata hoặc text: " + str(chunk.get("chunk_id")))
    version = chunk["source_version"]
    if version not in PILOT_VERSIONS or not valid_source_url(chunk["url"], version):
        raise DataError("Nguồn chunk không đúng phiên bản/miền")
    if version == "3.12" and (not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", chunk["module"])
                              or urlsplit(chunk["url"]).path != f"/3.12/library/{chunk['module']}.html"
                              or chunk["evidence_role"] != "ordinary"):
        raise DataError("Đoạn nguồn nằm ngoài kho thử nghiệm 3.12")
    targets = chunk.get("history_targets")
    if not isinstance(targets, list) or any(v not in VERSIONS for v in targets):
        raise DataError("history_targets không hợp lệ")
    if chunk["evidence_role"] == "ordinary":
        if targets:
            raise DataError("ordinary không được có history_targets")
    elif chunk["evidence_role"] == "history_note":
        if (not targets or chunk.get("review_status") != "human_reviewed"
                or not chunk.get("reviewer") or not chunk.get("reviewed_at")):
            raise DataError("history_note chưa được người rà soát")
    else:
        raise DataError("evidence_role không hợp lệ")


def eligible(chunk, version):
    if chunk.get("evidence_role") == "ordinary":
        return chunk.get("source_version") == version
    return (chunk.get("evidence_role") == "history_note"
            and chunk.get("review_status") == "human_reviewed"
            and bool(chunk.get("reviewer")) and bool(chunk.get("reviewed_at"))
            and version in chunk.get("history_targets", []))
