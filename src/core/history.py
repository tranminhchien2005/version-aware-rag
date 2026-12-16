"""Read saved application results without models, network calls or log mutation."""
from collections import deque
import csv
from datetime import datetime
from io import StringIO
import json
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

from ..compatibility.api_lifecycle import DOCUMENTATION_MODE
from .common import DataError, STATUSES, csv_text_cell, redact

COMPARISON_FILTER = "So sánh 3.10 và 3.11"
UNSPECIFIED_VERSION_FILTER = "Chưa chọn phiên bản"
RECORD_MODES = ("A", "B", "C", DOCUMENTATION_MODE)


def history_search_key(text):
    decomposed = unicodedata.normalize("NFD", text.strip().casefold().replace("đ", "d"))
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def find_history_run(entries, query):
    run_id = query.strip().removeprefix("Mã lượt · ").strip()
    if not run_id:
        return None
    for entry in entries:
        for record in entry["attempts"]:
            if record.get("run_id") == run_id:
                return entry, record
    return None


def local_record_time(value):
    try:
        return datetime.fromisoformat(value).astimezone()
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def filter_history(entries, query="", versions=(), statuses=(), *, modes=(), start_date=None, end_date=None):
    """Keep a whole question when a current result matches the selected mode and status."""
    entries = list(entries)
    match = find_history_run(entries, query)
    if match:
        entries = [match[0]]
        query = ""
    else:
        query = history_search_key(query)
    versions, statuses, modes = set(versions), set(statuses), set(modes)
    matches = []
    for entry in entries:
        if start_date is not None or end_date is not None:
            local_time = local_record_time(entry.get("created_at"))
            if local_time is None:
                continue
            day = local_time.date()
            if (start_date is not None and day < start_date) or (end_date is not None and day > end_date):
                continue
        actual = set(entry["versions"])
        version_matches = (not versions or bool(versions & actual)
                           or (COMPARISON_FILTER in versions and actual == {"3.10", "3.11"})
                           or (len(actual) == 2 and "3.12" in actual and
                               "So sánh " + " và ".join(sorted(actual)) in versions)
                           or (UNSPECIFIED_VERSION_FILTER in versions and not actual))
        result_matches = not (modes or statuses) or any(
            (not modes or r["mode"] in modes) and (not statuses or r["status"] in statuses)
            for r in entry["records"]
        )
        if version_matches and result_matches and (not query or query in history_search_key(entry["question"])):
            matches.append(entry)
    return matches


def paginate_history(entries, page=1, page_size=25):
    """Slice whole question groups after filtering, preserving A/B/C pairs."""
    if type(page_size) is not int or page_size < 1 or type(page) is not int:
        raise ValueError("Số trang và số câu mỗi trang phải là số nguyên; số câu phải dương")
    total = len(entries)
    pages = max(1, (total + page_size - 1) // page_size)
    page = min(max(1, page), pages)
    offset = (page - 1) * page_size
    return {"entries": entries[offset:offset + page_size], "page": page, "pages": pages,
            "total": total, "start": offset + 1 if total else 0, "end": min(offset + page_size, total)}


def render_history_csv(entries):
    """Export each current result for the supplied question groups."""
    buffer = StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(("Mã nhóm", "Câu hỏi", "Phiên bản Python", "Cấu hình", "Trạng thái", "Mã lượt", "Thời điểm"))
    for entry in entries:
        versions = ", ".join(entry["versions"])
        for record in entry["records"]:
            values = (entry["id"], entry["question"], versions, record["mode"],
                      record["status"], record["run_id"], record["created_at"])
            writer.writerow(csv_text_cell(redact(value)) for value in values)
    return buffer.getvalue().encode("utf-8-sig")


def valid_record(record):
    if not isinstance(record, dict):
        return False
    if any(not isinstance(record.get(key), str) for key in ("run_id", "question", "answer", "created_at")):
        return False
    if not record["run_id"] or record.get("mode") not in RECORD_MODES or record.get("status") not in STATUSES:
        return False
    if any(record.get(key) is not None and not isinstance(record[key], str)
           for key in ("config_version", "interaction_id", "paired_b_run_id", "generation_retry_of", "verification_retry_of")):
        return False
    versions = record.get("requested_versions")
    if not isinstance(versions, list) or any(not isinstance(v, str) for v in versions):
        return False
    citations = record.get("citations")
    if not isinstance(citations, list):
        return False
    for citation in citations:
        if not isinstance(citation, dict) or any(not isinstance(citation.get(k), str)
                for k in ("chunk_id", "url", "source_version", "section", "text")):
            return False
        try:
            url = urlsplit(citation["url"])
            if url.scheme not in ("http", "https") or not url.hostname:
                return False
        except ValueError:
            return False
    if record["mode"] == DOCUMENTATION_MODE and record["status"] == "answer":
        ids = {citation["chunk_id"] for citation in citations}
        excerpts = record.get("documentation_excerpts")
        return (isinstance(excerpts, list) and bool(excerpts) and all(
            isinstance(p, dict) and isinstance(p.get("text"), str) and isinstance(p.get("ids"), list)
            and bool(p["ids"]) and all(isinstance(cid, str) and cid in ids for cid in p["ids"])
            for p in excerpts))
    return True


def group_records(records):
    """Use explicit interaction/parent IDs, never guesses based on question text."""
    by_id = {r["run_id"]: r for r in records}
    parents = {rid: rid for rid in by_id}

    def find(rid):
        while parents[rid] != rid:
            parents[rid] = parents[parents[rid]]
            rid = parents[rid]
        return rid

    def join(left, right):
        if (left["question"] == right["question"]
                and left["requested_versions"] == right["requested_versions"]
                and left.get("config_version") == right.get("config_version")):
            parents[find(left["run_id"])] = find(right["run_id"])

    interactions = {}
    for record in records:
        interaction = record.get("interaction_id")
        if isinstance(interaction, str) and interaction:
            key = (interaction, record["question"], tuple(record["requested_versions"]), record.get("config_version"))
            if key in interactions:
                join(record, interactions[key])
            else:
                interactions[key] = record
        for field in ("paired_b_run_id", "generation_retry_of", "verification_retry_of"):
            parent = by_id.get(record.get(field)) if isinstance(record.get(field), str) else None
            if parent and ((field == "paired_b_run_id" and record["mode"] == "C" and parent["mode"] == "B")
                           or (field != "paired_b_run_id" and parent["mode"] == record["mode"])):
                join(record, parent)

    groups = {}
    for position, record in enumerate(records):
        key = find(record["run_id"])
        group = groups.setdefault(key, {"id": record["run_id"], "question": record["question"],
                                       "versions": record["requested_versions"], "attempts": []})
        group["attempts"].append(record)
        group.update(created_at=record["created_at"], position=position)
    for group in groups.values():
        latest = {r["mode"]: r for r in group["attempts"]}
        # Older journals only recorded the executed steps. A lone B is ambiguous.
        mode = next((r["requested_mode"] for r in group["attempts"] if r.get("requested_mode") in ("C", "ABC")), None)
        if mode is None:
            mode = "ABC" if {"A", "B"} <= latest.keys() else next(m for m in reversed(RECORD_MODES) if m in latest)
        group["requested_mode"] = mode
        group["pending_verification"] = ("B" in latest and mode in ("C", "ABC")
                                          and latest.get("C", {}).get("paired_b_run_id") != latest["B"]["run_id"])
        if group["pending_verification"]:
            latest.pop("C", None)
        group["records"] = [latest[mode] for mode in RECORD_MODES if mode in latest]
    return sorted(groups.values(), key=lambda entry: entry["position"], reverse=True)


def load_history(path, limit=None):
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("Giới hạn lịch sử phải là số nguyên dương")
    kept = deque(maxlen=limit)
    skipped = 0
    count = 0
    try:
        with Path(path).open("rb") as stream:
            for line in stream:
                if not line.strip():
                    continue
                try:
                    record = json.loads(line.decode("utf-8-sig"))
                except (UnicodeError, ValueError, RecursionError):
                    skipped += 1
                    continue
                try:
                    safe_record = redact(record) if valid_record(record) else None
                except (TypeError, ValueError, RecursionError):
                    safe_record = None
                if safe_record is None:
                    skipped += 1
                    continue
                kept.append(safe_record)
                count += 1
    except FileNotFoundError:
        return {"entries": [], "skipped_lines": 0, "older_records": 0}
    except OSError as exc:
        raise DataError("Không đọc được lịch sử. Kiểm tra quyền đọc và tệp nhật ký.") from exc
    unique = {}
    for record in kept:
        if record["run_id"] in unique:
            skipped += 1
        else:
            unique[record["run_id"]] = record
    return {"entries": group_records(list(unique.values())), "skipped_lines": skipped,
            "older_records": max(0, count - limit) if limit is not None else 0}
