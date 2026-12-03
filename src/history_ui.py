"""Offline application history, separate from approved experiment playback."""
from datetime import datetime

import streamlit as st

from .api_lifecycle import DOCUMENTATION_MODE
from .common import ROOT, DataError, load_environment, redact
from .history import COMPARISON_FILTER, UNSPECIFIED_VERSION_FILTER, filter_history, load_history, paginate_history
from .history_actions import retry_options, retry_saved_result
from .source_ui import show_documentation_answer, show_retrieved_sources

APPLICATION_LOG = ROOT / "results/runs/application.jsonl"
LABELS = {"answer": "Có câu trả lời", "error": "Lỗi xử lý", "clarify": "Cần làm rõ",
          "insufficient_evidence": "Chưa đủ bằng chứng", "out_of_scope": "Ngoài phạm vi"}


def record_time(value):
    try:
        return datetime.fromisoformat(value).astimezone().strftime("%d/%m/%Y %H:%M:%S")
    except (ValueError, TypeError, OverflowError, OSError):
        return "Không rõ thời điểm"


def prepare_question(entry):
    versions = entry["versions"]
    selection = versions[0] if len(versions) == 1 and versions[0] in ("3.10", "3.11") else "Chưa chọn"
    if set(versions) == {"3.10", "3.11"}:
        selection = "So sánh 3.10 và 3.11"
    compare = entry["requested_mode"] == "ABC"
    mode = "B" if compare or entry["requested_mode"] == DOCUMENTATION_MODE else entry["requested_mode"]
    labels = {"A": "A — Kho chung", "B": "B — Lọc phiên bản", "C": "C — Lọc và kiểm chứng"}
    st.session_state.update(app_view="Hỏi đáp tài liệu", question_text=entry["question"],
                            requested_version=selection, answer_mode=labels[mode], compare_modes=compare)
    for key in ("records", "b_drafts", "source_lookup"):
        st.session_state.pop(key, None)


def show_record(record):
    from_documents = record["mode"] == DOCUMENTATION_MODE
    st.subheader("Đối chiếu trực tiếp tài liệu" if from_documents else "Cấu hình " + record["mode"])
    st.caption(record_time(record["created_at"]) + " · " + LABELS[record["status"]])
    if from_documents:
        show_documentation_answer(record)
    else:
        st.text(record["answer"])
        error = record.get("error")
        if record["status"] == "error" and isinstance(error, dict) and isinstance(error.get("message"), str):
            st.info(error["message"])
        show_retrieved_sources(record)
        if record["status"] == "answer":
            for citation in record["citations"]:
                with st.expander(f"{citation['chunk_id']} · Python {citation['source_version']} · {citation['section']}"):
                    st.text(citation["text"])
                    st.link_button("Mở tài liệu gốc", citation["url"])
    with st.expander("Chi tiết lượt đã lưu"):
        st.json({key: record[key] for key in ("run_id", "paired_b_run_id", "generation_retry_of", "verification_retry_of",
                                            "usage", "verification", "question_coverage") if key in record})


def reset_filters():
    st.session_state.update(history_search="", history_versions=[], history_statuses=[], history_page=1)
    clear_history_selection()


def clear_history_selection():
    st.session_state.pop("history_entry", None)


def change_page(delta, pages):
    st.session_state["history_page"] = min(pages, max(1, st.session_state.get("history_page", 1) + delta))
    clear_history_selection()


def show_history():
    st.title("Lịch sử hỏi đáp")
    st.caption("Câu hỏi, kết quả và nguồn đã lưu trên máy. Mở lại lịch sử không gọi Gemini.")
    load_environment()
    try:
        history = load_history(APPLICATION_LOG)
    except DataError as exc:
        st.error(str(exc))
        return
    if history["skipped_lines"]:
        st.warning(f"Đã bỏ qua {history['skipped_lines']} dòng nhật ký lỗi hoặc trùng; các lượt hợp lệ vẫn mở được.")
    if not history["entries"]:
        st.info("Chưa có lịch sử hỏi đáp. Kết quả mới sẽ được lưu sau khi bạn gửi câu hỏi.")
        return
    focus = st.session_state.pop("history_focus_run_id", None)
    notice = st.session_state.pop("history_retry_notice", None)
    status_keys = {label: key for key, label in LABELS.items()}
    selected_statuses = [status_keys[label] for label in st.session_state.get("history_statuses", []) if label in status_keys]
    if focus and selected_statuses:
        focused = next((entry for entry in history["entries"]
                        if any(r["run_id"] == focus for r in entry["attempts"])), None)
        if focused and not filter_history([focused], statuses=selected_statuses):
            # Before creating widgets: show the new result without contradicting
            # an active error-only filter or changing the question/version filters.
            st.session_state["history_statuses"] = []
            st.info("Đã bỏ bộ lọc trạng thái để hiển thị kết quả vừa thử lại.")
    if notice:
        (st.warning if notice["failed"] else st.success)(notice["message"])
    query = st.text_input("Tìm câu hỏi", key="history_search")
    observed = {version for entry in history["entries"] for version in entry["versions"] if version}
    version_options = ["3.10", "3.11", COMPARISON_FILTER, UNSPECIFIED_VERSION_FILTER]
    version_options.extend(sorted(observed - set(version_options)))
    version_column, status_column = st.columns(2)
    versions = version_column.multiselect("Phiên bản Python", version_options, key="history_versions")
    statuses = status_column.multiselect("Trạng thái kết quả", list(LABELS.values()), key="history_statuses")
    st.caption("Để trống để xem tất cả. Bộ lọc trạng thái dựa trên kết quả mới nhất của từng cách trả lời.")
    st.button("Xóa bộ lọc", on_click=reset_filters, disabled=not (query.strip() or versions or statuses))
    entries = filter_history(history["entries"], query, versions, [status_keys[label] for label in statuses])
    st.caption(f"Tìm thấy {len(entries)}/{len(history['entries'])} lượt hỏi.")
    signature = (query.strip().casefold(), tuple(sorted(versions)), tuple(sorted(statuses)))
    if st.session_state.get("history_filter_signature") != signature:
        st.session_state["history_filter_signature"] = signature
        st.session_state["history_page"] = 1
        clear_history_selection()
    if not entries:
        st.info("Không có câu hỏi khớp các bộ lọc đang chọn.")
        return
    if focus:
        position = next((i for i, entry in enumerate(entries)
                         if any(r["run_id"] == focus for r in entry["attempts"])), None)
        if position is not None:
            st.session_state["history_page"] = position // 25 + 1
    page = paginate_history(entries, st.session_state.get("history_page", 1))
    st.session_state["history_page"] = page["page"]
    if page["pages"] > 1:
        previous, number, following = st.columns([1, 2, 1])
        previous.button("Trang trước", disabled=page["page"] == 1, on_click=change_page, args=(-1, page["pages"]))
        number.number_input("Trang", min_value=1, max_value=page["pages"], step=1,
                            key="history_page", on_change=clear_history_selection)
        following.button("Trang sau", disabled=page["page"] == page["pages"], on_click=change_page, args=(1, page["pages"]))
    st.caption(f"Trang {page['page']}/{page['pages']} · Lượt {page['start']}–{page['end']} trên {page['total']} · 25 lượt/trang")
    choices = {f"{number}. {record_time(e['created_at'])} · {' / '.join(e['versions']) or 'Chưa chọn phiên bản'} · "
               f"{' '.join(e['question'].split())[:80]}": e for number, e in enumerate(page["entries"], page["start"])}
    if focus:
        label = next((label for label, entry in choices.items()
                      if any(r["run_id"] == focus for r in entry["attempts"])), None)
        if label is not None:
            st.session_state["history_entry"] = label
    selected = st.selectbox("Câu hỏi đã lưu", list(choices), key="history_entry")
    entry = choices[selected]
    st.text(entry["question"])
    st.caption("Python " + (", ".join(entry["versions"]) or "chưa chọn"))
    st.button("Đưa câu hỏi vào biểu mẫu", on_click=prepare_question, args=(entry,))
    if entry["pending_verification"]:
        st.warning("Bản B mới nhất chưa có kết quả C đi kèm.")
    for record in entry["records"]:
        show_record(record)
    options = retry_options(entry)
    if options:
        st.caption("Nhấn thử lại sẽ gọi Gemini và lưu thêm kết quả; lượt cũ vẫn được giữ.")
    elif any(r["status"] == "error" for r in entry["records"]):
        st.info("Lượt này không có lỗi tạm thời đủ dữ liệu để thử lại. Bạn có thể đưa câu hỏi vào biểu mẫu để gửi yêu cầu mới.")
    for option in options:
        if st.button(option["label"], key="history_retry_" + option["record"]["run_id"]):
            try:
                with st.spinner("Đang thử lại từ dữ liệu đã lưu..."):
                    results = retry_saved_result(APPLICATION_LOG, option["record"]["run_id"])
                failed = any(r["status"] == "error" for r in results)
                st.session_state["history_focus_run_id"] = results[-1]["run_id"]
                st.session_state["history_retry_notice"] = {
                    "failed": failed, "message": "Đã lưu lượt thử lại. Dịch vụ vẫn báo lỗi; xem kết quả mới bên dưới." if failed
                    else "Đã lưu kết quả thử lại. Bạn có thể mở lại sau khi tắt ứng dụng."}
                st.rerun()
            except Exception as exc:
                st.error(redact(str(exc)))
    if len(entry["attempts"]) > len(entry["records"]):
        with st.expander("Các lần đã lưu của câu hỏi này"):
            attempts = {f"{number}. {record_time(r['created_at'])} · {r['mode']} · {LABELS[r['status']]}": r
                        for number, r in enumerate(reversed(entry["attempts"]), 1)}
            chosen = st.selectbox("Lần đã lưu", list(attempts))
            show_record(attempts[chosen])
