"""Display and export answers and their sources."""
import re
from urllib.parse import quote

import streamlit as st

from ..compatibility.api_lifecycle import DOCUMENTATION_MODE, later_addition
from ..core.common import DataError, redact
from ..core.version_policy import eligible, validate_chunk

RESULT_LABELS = {"answer": "Có câu trả lời", "error": "Lỗi xử lý", "clarify": "Cần làm rõ",
                 "insufficient_evidence": "Chưa đủ bằng chứng", "out_of_scope": "Ngoài phạm vi"}
MISSING_CITATION = "Câu trả lời chưa trích đoạn nào từ tài liệu Python {}."
PENDING_VERIFICATION = "Bản B mới nhất chưa có kết quả C đi kèm."
_MARKDOWN_PUNCTUATION = re.compile(r"([\\`*_{}\[\]()#+\-.!<>|~&])")
_VERDICT_LABELS = {"supported": "Có căn cứ", "contradicted": "Mâu thuẫn với nguồn",
                   "insufficient": "Chưa đủ bằng chứng"}


def _show_source(passage, number, *, note=None):
    chunk_id = passage["chunk_id"]
    label = f"{number}. {passage['section']} · Python {passage['source_version']}"
    if note:
        label += " · Ghi chú lịch sử"
    if len(chunk_id) < 20:
        label += " · " + chunk_id
    with st.expander(label):
        st.text(passage["text"])
        st.link_button("Mở tài liệu gốc", passage["url"])
        st.caption("Mã đoạn · " + chunk_id)
        if note:
            st.caption(note)


def show_excerpt(paragraph, urls):
    st.text(paragraph["text"])
    st.markdown(" · ".join(f"[{cid}]({urls[cid]})" for cid in paragraph["ids"]))


def _citation_groups(record):
    requested = list(dict.fromkeys(record["requested_versions"]))
    groups = {version: [] for version in requested}
    for source in record["citations"]:
        groups.setdefault(source["source_version"], []).append(source)
    if len(requested) < 2:
        return {version: sources for version, sources in groups.items() if sources}
    return groups


def show_answer_citations(record):
    show_claim_review(record)
    if record["status"] != "answer":
        return
    comparing = len(set(record["requested_versions"])) > 1
    for version, sources in _citation_groups(record).items():
        if comparing:
            st.markdown(f"**Nguồn trích từ tài liệu Python {version}**")
            if not sources:
                st.caption(MISSING_CITATION.format(version))
        for number, source in enumerate(sources, 1):
            note = None
            if source.get("evidence_role") == "history_note":
                saved_targets = source.get("history_targets")
                targets = ", ".join(v for v in saved_targets if isinstance(v, str)) if isinstance(saved_targets, list) else ""
                note = f"Ghi chú lịch sử áp dụng cho Python {targets}." if targets else "Ghi chú lịch sử."
            _show_source(source, number, note=note)


def _items(value):
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def _strings(value):
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


def show_claim_review(record):
    """Explain saved verdicts without publishing rejected draft text or calling a model."""
    status = record.get("status")
    if status not in ("answer", "insufficient_evidence"):
        return
    verified = record.get("mode") == "C"
    coverage = record.get("question_coverage")
    if verified and isinstance(coverage, dict) and coverage.get("complete") is False:
        st.warning("Bản nháp chưa trả lời đủ ý.")
        if isinstance(coverage.get("reason"), str):
            st.text(redact(coverage["reason"]))
    verdicts = {v["claim_id"]: v for v in _items(record.get("verification"))
                if isinstance(v.get("claim_id"), str) and isinstance(v.get("label"), str)
                and v["label"] in _VERDICT_LABELS} if verified else {}
    claims = _items(record.get("claims" if status == "answer" else "draft_claims"))
    if status != "answer":
        claims = [c for c in claims if isinstance(c.get("claim_id"), str) and c["claim_id"] in verdicts]
    if not claims:
        return
    sources = {}
    for item in _items(record.get("evidence")):
        try:
            validate_chunk(item)
        except DataError:
            continue
        sources[item["chunk_id"]] = item
    st.markdown("**Đối chiếu từng ý**")
    if status != "answer":
        st.caption("Bản nháp không được công bố. Các đoạn dưới đây dùng để kiểm tra lý do từ chối.")
    for number, claim in enumerate(claims, 1):
        cid = claim.get("claim_id")
        verdict = verdicts.get(cid, {}) if isinstance(cid, str) else {}
        label = _VERDICT_LABELS.get(verdict.get("label"), "Chưa kiểm chứng")
        versions = ", ".join(_strings(claim.get("applies_to")))
        title = f"Ý {number} · {label}" + (f" · Python {versions}" if versions else "")
        with st.expander(title):
            if status == "answer" and isinstance(claim.get("text"), str):
                st.text(claim["text"])
            if isinstance(verdict.get("reason"), str):
                st.text(redact(verdict["reason"]))
            chosen = _strings(verdict.get("evidence_ids")) if verdict else _strings(claim.get("evidence_ids"))
            missing = _strings(verdict.get("missing_evidence_ids"))
            if not chosen:
                st.caption("Không có đoạn nguồn được chọn cho ý này.")
            for key in dict.fromkeys(chosen + missing):
                item = sources.get(key)
                if item is None:
                    st.caption("Không tìm thấy đoạn gốc trong lượt đã lưu.")
                    continue
                note = "Đoạn còn thiếu trong trích dẫn" if key in missing else "Đoạn được đối chiếu"
                st.caption(f"{note} · Python {item['source_version']} · {key}")
                st.text(item["text"])
                url = quote(item["url"], safe="/:#?&=%._-")
                st.markdown(f"[Xem đoạn trong tài liệu Python](<{url}>)")


def _markdown_text(value):
    return _MARKDOWN_PUNCTUATION.sub(r"\\\1", redact(value))


def _append_verification_report(report, record):
    raw_verdicts = record.get("verification")
    if not isinstance(raw_verdicts, list):
        raw_verdicts = []
    verdicts = [item for item in raw_verdicts if isinstance(item, dict)
                and isinstance(item.get("claim_id"), str) and isinstance(item.get("label"), str)
                and item["label"] in _VERDICT_LABELS]
    coverage = record.get("question_coverage")
    has_coverage = isinstance(coverage, dict) and type(coverage.get("complete")) is bool
    if not verdicts and not has_coverage:
        return

    report.extend(("", "### Kiểm chứng của C", ""))
    if has_coverage:
        label = "Đủ ý" if coverage["complete"] else "Chưa đủ ý"
        reason = coverage.get("reason")
        report.append(f"Độ phủ câu hỏi · {label}")
        if isinstance(reason, str) and reason:
            report.extend(("", _markdown_text(reason)))
        report.append("")

    published = record.get("claims") if record["status"] == "answer" else None
    if not isinstance(published, list):
        published = []
    claims = {item["claim_id"]: item["text"] for item in published if isinstance(item, dict)
              and isinstance(item.get("claim_id"), str) and isinstance(item.get("text"), str)}
    for verdict in verdicts:
        claim_id = verdict["claim_id"]
        label = _VERDICT_LABELS[verdict["label"]]
        result = f"- Nhận định {_markdown_text(claim_id)} · **{label}**"
        if verdict["label"] == "supported" and claim_id in claims:
            result += " · " + _markdown_text(" ".join(claims[claim_id].split()))
        report.append(result)
        reason = verdict.get("reason")
        if isinstance(reason, str) and reason:
            report.append("  " + _markdown_text(" ".join(reason.split())))


def _result_report(records, *, markdown, pending_verification, saved_attempt=False, comparison=False):
    text = _markdown_text if markdown else str
    versions = ", ".join(records[0]["requested_versions"])
    report = ["# Câu hỏi", ""] if markdown else ["Câu hỏi"]
    if comparison:
        report = ["# Đối chiếu hai lần đã lưu", "", "## Câu hỏi", ""]
    report.extend((text(records[0]["question"]), "", text(f"Phiên bản Python · {versions or 'Chưa chọn'}")))
    if pending_verification:
        report.extend(("", PENDING_VERIFICATION))
    for number, record in enumerate(records, 1):
        docs = record["mode"] == DOCUMENTATION_MODE
        label = "Đối chiếu trực tiếp tài liệu" if docs else f"Cấu hình {record['mode']}"
        section = f"{label} · {RESULT_LABELS[record['status']]}"
        if comparison:
            section = f"Lần {number} · {section}"
        report.extend(("", f"## {text(section)}", "") if markdown else ("", section))
        report.append(text(f"Mã lượt · {record['run_id']}"))
        if saved_attempt:
            report.append(text(f"Thời điểm · {record['created_at']}"))
        report.extend(("", text(record["answer"])))
        if markdown and record["mode"] == "C":
            _append_verification_report(report, record)
        if record["status"] != "answer":
            continue
        if docs:
            for paragraph in record["documentation_excerpts"]:
                ids = " ".join(f"[{cid}]" for cid in paragraph["ids"])
                report.extend(("", text(paragraph["text"]), text(ids)))
        for version, sources in _citation_groups(record).items():
            heading = f"Nguồn trích từ tài liệu Python {version}"
            report.extend(("", f"### {text(heading)}", "") if markdown else ("", heading))
            if not sources:
                report.append(text(MISSING_CITATION.format(version)))
            for source in sources:
                if markdown:
                    url = quote(redact(source["url"]), safe=":/?#[]@!$&'()*+,;=%")
                    report.append(f"- [{text(source['chunk_id'])}](<{url}>) · {text(source['section'])}")
                else:
                    report.extend((f"[{source['chunk_id']}] {source['section']}", source["url"]))
    return redact("\n".join(report) + "\n")


def show_comparison_download(first, second):
    st.download_button("Tải bản đối chiếu (.md)",
                       data=_result_report([first, second], markdown=True, pending_verification=False,
                                           saved_attempt=True, comparison=True),
                       file_name="doi-chieu-hai-lan-thu.md", mime="text/markdown", on_click="ignore")


def show_result_download(records, *, pending_verification=False, saved_attempt=False):
    if not records:
        return
    filename = "ket-qua-hoi-dap"
    label = "Tải kết quả hỏi đáp"
    if saved_attempt:
        record = records[0]
        run_name = re.sub(r"[^a-zA-Z0-9_-]", "_", record["run_id"])[:32]
        filename = f"ket-qua-lan-luu-{record['mode'].lower()}-{run_name}"
        label = "Tải lần đã lưu"
    if len(records) > 1:
        all_results = "Tất cả"
        scope = st.radio("Kết quả cần tải", [all_results, *(r["mode"] for r in records)], horizontal=True)
        if scope != all_results:
            records = [r for r in records if r["mode"] == scope]
            filename += "-" + scope.lower()
            pending_verification = pending_verification and scope == "B"
    txt, md = st.columns(2)
    with txt:
        st.download_button(f"{label} (.txt)",
                           data=_result_report(records, markdown=False, pending_verification=pending_verification,
                                               saved_attempt=saved_attempt),
                           file_name=filename + ".txt", mime="text/plain", on_click="ignore")
    with md:
        st.download_button(f"{label} (.md)",
                           data=_result_report(records, markdown=True, pending_verification=pending_verification,
                                               saved_attempt=saved_attempt),
                           file_name=filename + ".md", mime="text/markdown", on_click="ignore")


def show_version_note(record, get_index):
    if (record["mode"] != "B" or record["status"] != "insufficient_evidence"
            or record.get("config", {}).get("pilot_312")):
        return
    try:
        comparison = later_addition(record["question"], record["requested_versions"], get_index)
    except (DataError, OSError, ValueError):
        st.caption("Không tải được ghi chú phiên bản bổ sung.")
        return
    if comparison:
        note = comparison["lifecycle"]
        st.info(f"Đối chiếu thêm ngoài phiên bản đã chọn — {comparison['symbol']} "
                f"được thêm từ Python {note['version']}. Chọn {note['version']} để tra cách dùng.")
        for paragraph in note["evidence"]:
            show_excerpt(paragraph, note["urls"])


def show_documentation_answer(record):
    if record["status"] != "answer":
        display = st.error if record["status"] == "error" else st.info
        display(record["answer"])
        return
    st.text(record["answer"])
    urls = {c["chunk_id"]: c["url"] for c in record["citations"]}
    for paragraph in record["documentation_excerpts"]:
        show_excerpt(paragraph, urls)


def show_passages(result):
    if result["status"] != "ready":
        st.info(result["message"])
    elif missing_versions := result.get("missing_versions"):
        versions = " và ".join(missing_versions)
        st.info(f"Chưa tìm thấy đoạn tài liệu cho `{result['symbol']}` trong chỉ mục Python {versions}.")
    elif not result["evidence"]:
        st.info("Chưa tìm được đoạn phù hợp. Thử nhập tên đầy đủ của hàm, chẳng hạn json.loads, và kiểm tra phiên bản.")
    if result["evidence"]:
        st.caption(f"Tìm thấy {len(result['evidence'])} đoạn · Mở từng đoạn để đọc và xem liên kết tới tài liệu gốc.")
    for number, passage in enumerate(result["evidence"], 1):
        _show_source(passage, number)


def _retrieval_progress(record, has_sources):
    stages = record.get("stage_ms")
    stages = stages if isinstance(stages, dict) else {}
    error = record.get("error")
    if isinstance(error, dict) and error.get("type") == "LogError":
        return "Bước lưu lịch sử gặp lỗi."
    mode = record.get("mode")
    if mode == "C" and ("verify" in stages or record.get("question_coverage") or record.get("verification_units")):
        step = "kiểm chứng"
    elif "generate" in stages and (mode != "C" or not record.get("draft_claims")):
        step = "tạo câu trả lời"
    else:
        step = None
    if step and record["status"] == "error":
        return f"Bước {step} gặp lỗi sau khi tra cứu tài liệu."
    if step and record["status"] == "insufficient_evidence":
        return f"Bước {step} chưa xác nhận đủ căn cứ từ tài liệu đã tìm."
    if not has_sources and "load_index" in stages and "retrieve" not in stages:
        return "Bước tra cứu gặp lỗi trước khi trả về đoạn tài liệu."
    if not has_sources and "retrieve" in stages and record.get("evidence") == []:
        return "Bước tra cứu chưa trả về đoạn tài liệu nào."
    return None


def show_retrieved_sources(record):
    """Show saved retrieval results when the system has no answer to publish."""
    if record["status"] not in ("error", "insufficient_evidence"):
        return
    evidence = record.get("evidence")
    by_version = {}
    seen = set()
    for passage in evidence if isinstance(evidence, list) else ():
        if not isinstance(passage, dict):
            continue
        try:
            validate_chunk(passage)
        except DataError:
            continue
        if passage["chunk_id"] not in seen:
            by_version.setdefault(passage["source_version"], []).append(passage)
            seen.add(passage["chunk_id"])

    if progress := _retrieval_progress(record, bool(by_version)):
        st.caption(progress)
    if not by_version:
        return

    st.markdown("**Đoạn tài liệu đã tìm được**")
    st.caption("Dùng các đoạn này để tự đối chiếu với câu hỏi.")
    requested = record["requested_versions"]
    missing = [version for version in requested if not any(
        eligible(passage, version) for rows in by_version.values() for passage in rows
    )]
    if missing:
        st.caption(f"Chưa tìm được đoạn phù hợp với Python {', '.join(missing)}.")
    for version, passages in sorted(by_version.items()):
        outside = " · ngoài phiên bản được hỏi" if requested and version not in requested else ""
        st.markdown(f"**Tài liệu Python {version}{outside}**")
        for number, passage in enumerate(passages, 1):
            note = None
            if passage["evidence_role"] == "history_note":
                targets = ", ".join(passage["history_targets"])
                note = f"Ghi chú lịch sử đã rà soát cho Python {targets}."
            _show_source(passage, number, note=note)
