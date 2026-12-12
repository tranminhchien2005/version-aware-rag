"""Display source lookups and the passages retained on incomplete answers."""
import streamlit as st

from .common import DataError
from .version_policy import eligible, validate_chunk


def _show_source(passage, label, *, note=None):
    with st.expander(label):
        st.text(passage["text"])
        st.link_button("Mở tài liệu gốc", passage["url"])
        if note:
            st.caption(note)


def show_excerpt(paragraph, urls):
    st.text(paragraph["text"])
    st.markdown(" · ".join(f"[{cid}]({urls[cid]})" for cid in paragraph["ids"]))


def show_answer_citations(record):
    if record["status"] != "answer":
        return
    by_version = {}
    for source in record["citations"]:
        by_version.setdefault(source["source_version"], []).append(source)
    requested = record["requested_versions"]
    comparing = len(set(requested)) > 1
    for version in dict.fromkeys([*requested, *by_version]):
        if comparing:
            st.markdown(f"**Nguồn trích từ tài liệu Python {version}**")
            if version not in by_version:
                st.caption(f"Câu trả lời chưa trích đoạn nào từ tài liệu Python {version}.")
        for source in by_version.get(version, []):
            note = None
            if source.get("evidence_role") == "history_note":
                saved_targets = source.get("history_targets")
                targets = ", ".join(v for v in saved_targets if isinstance(v, str)) if isinstance(saved_targets, list) else ""
                note = f"Ghi chú lịch sử áp dụng cho Python {targets}." if targets else "Ghi chú lịch sử."
            _show_source(source, f"{source['chunk_id']} · Python {version} · {source['section']}", note=note)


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
        st.info("Không tìm được đoạn nguồn phù hợp trong ngân sách ngữ cảnh.")
    for passage in result["evidence"]:
        _show_source(passage, f"Python {passage['source_version']} · {passage['section']} · {passage['chunk_id']}")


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
        for passage in passages:
            label = f"{passage['section']} · {passage['chunk_id']}"
            note = None
            if passage["evidence_role"] == "history_note":
                label += " · Ghi chú lịch sử"
                targets = ", ".join(passage["history_targets"])
                note = f"Ghi chú lịch sử đã rà soát cho Python {targets}."
            _show_source(passage, label, note=note)
