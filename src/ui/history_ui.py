"""Offline application history, separate from approved experiment playback."""

import streamlit as st
from .guide import MODE_NAMES, show_intro

from ..compatibility.api_lifecycle import DOCUMENTATION_MODE
from ..core.common import ROOT, DataError, load_environment, redact
from ..core.history import (COMPARISON_FILTER, UNSPECIFIED_VERSION_FILTER, filter_history, find_history_run,
                      history_search_key, load_history, local_record_time, paginate_history, render_history_csv)
from .history_actions import retry_options, retry_saved_result
from .search_mode import saved_mode
from .source_ui import (PENDING_VERIFICATION, RESULT_LABELS, show_answer_citations,
                        show_comparison_download, show_documentation_answer, show_result_download,
                        show_retrieved_sources)

APPLICATION_LOG = ROOT / ".local/application.jsonl"


def record_time(value):
    local_time = local_record_time(value)
    return local_time.strftime("%d/%m/%Y %H:%M:%S") if local_time else "Không rõ thời điểm"


def _pilot_entry(entry):
    config = entry["records"][0].get("config")
    return isinstance(config, dict) and config.get("pilot_312") is True


def prepare_question(entry):
    versions = entry["versions"]
    pilot = _pilot_entry(entry)
    selection = versions[0] if len(versions) == 1 and versions[0] in ("3.10", "3.11") else "Chưa chọn"
    if set(versions) == {"3.10", "3.11"}:
        selection = "So sánh 3.10 và 3.11"
    if pilot and "3.12" in versions and len(versions) <= 2 and set(versions) <= {"3.10", "3.11", "3.12"}:
        selection = "3.12" if len(versions) == 1 else "So sánh " + " và ".join(sorted(versions))
    compare = entry["requested_mode"] == "ABC"
    mode = "B" if compare or entry["requested_mode"] == DOCUMENTATION_MODE else entry["requested_mode"]
    st.session_state.update(app_view="Hỏi đáp tài liệu", question_text=entry["question"],
                            requested_version=selection, answer_mode=f"{mode} — {MODE_NAMES[mode]}", compare_modes=compare,
                            search_mode=saved_mode(entry["records"][0]), pilot_312=pilot,
                            small_312=pilot and not entry["records"][0]["config"].get("stdlib_312"))
    for key in ("records", "b_drafts", "source_lookup"):
        st.session_state.pop(key, None)


def show_record(record, *, matches_run_id=False):
    from_documents = record["mode"] == DOCUMENTATION_MODE
    st.subheader("Đối chiếu trực tiếp tài liệu" if from_documents else "Cấu hình " + record["mode"])
    caption = record_time(record["created_at"]) + " · " + RESULT_LABELS[record["status"]]
    if matches_run_id:
        caption += " · Khớp mã lượt tìm kiếm"
    st.caption(caption)
    if from_documents:
        show_documentation_answer(record)
    else:
        st.text(record["answer"])
        error = record.get("error")
        if record["status"] == "error" and isinstance(error, dict) and isinstance(error.get("message"), str):
            st.info(error["message"])
        show_retrieved_sources(record)
        show_answer_citations(record)
    with st.expander("Chi tiết lượt đã lưu"):
        st.json({key: record[key] for key in ("run_id", "paired_b_run_id", "generation_retry_of", "verification_retry_of",
                                            "usage", "verification", "question_coverage") if key in record})


def reset_filters():
    st.session_state.update(history_search="", history_versions=[], history_statuses=[], history_modes=[],
                            history_start_date=None, history_end_date=None, history_page=1)
    clear_history_selection()


def clear_history_selection():
    st.session_state.pop("history_entry", None)


def change_page(delta, pages):
    st.session_state["history_page"] = min(pages, max(1, st.session_state.get("history_page", 1) + delta))
    clear_history_selection()


def show_attempt_comparison(attempts, chosen, *, key, target_run_id=""):
    selected = attempts[chosen]
    alternatives = [label for label in attempts if label != chosen]
    default = next((i for i, label in enumerate(alternatives) if attempts[label]["mode"] == selected["mode"]), 0)
    other = st.selectbox("Lần để đối chiếu", alternatives, index=default, key=key + "_" + selected["run_id"])
    show_comparison_download(selected, attempts[other])
    selected_column, other_column = st.columns(2)
    for column, label in ((selected_column, chosen), (other_column, other)):
        with column:
            st.caption(label)
            record = attempts[label]
            st.caption(f"Mã lượt · {record['run_id']}")
            show_record(record, matches_run_id=record["run_id"] == target_run_id)


def show_history():
    show_intro("Lịch sử hỏi đáp", "Tìm lại câu hỏi, kết quả và nguồn đã lưu trên máy. "
               "Xem lịch sử không gọi Gemini.",
               steps=("Nhập một phần câu hỏi hoặc mã lượt. Thu hẹp kết quả theo phiên bản hoặc ngày nếu cần.",
                      "Chọn một lượt để đọc lại câu trả lời và tài liệu đi kèm.",
                      "Chọn **Đưa câu hỏi vào biểu mẫu** để sửa trước khi gửi lại."),
               tip="Không tìm thấy câu hỏi? Chọn **Xóa bộ lọc**. Thao tác này vẫn giữ nguyên lịch sử.")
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
    status_keys = {label: key for key, label in RESULT_LABELS.items()}
    selected_statuses = [status_keys[label] for label in st.session_state.get("history_statuses", []) if label in status_keys]
    if focus and selected_statuses:
        focused = next((entry for entry in history["entries"]
                        if any(r["run_id"] == focus for r in entry["attempts"])), None)
        if focused and not filter_history([focused], statuses=selected_statuses,
                                          modes=st.session_state.get("history_modes", [])):
            # Before creating widgets: show the new result without contradicting
            # an active error-only filter or changing the question/version filters.
            st.session_state["history_statuses"] = []
            st.info("Đã bỏ bộ lọc trạng thái để hiển thị kết quả vừa thử lại.")
    if notice:
        (st.warning if notice["failed"] else st.success)(notice["message"])
    query = st.text_input("Tìm câu hỏi hoặc mã lượt", key="history_search", placeholder="Nhập từ khóa hoặc dán mã lượt")
    observed = {version for entry in history["entries"] for version in entry["versions"] if version}
    version_options = ["3.10", "3.11", COMPARISON_FILTER, UNSPECIFIED_VERSION_FILTER]
    version_options.extend(sorted(observed - set(version_options)))
    for other in ("3.10", "3.11"):
        if any(set(entry["versions"]) == {other, "3.12"} for entry in history["entries"]):
            version_options.append(f"So sánh {other} và 3.12")
    version_column, status_column, mode_column = st.columns(3)
    versions = version_column.multiselect("Phiên bản Python", version_options, key="history_versions")
    statuses = status_column.multiselect("Trạng thái kết quả", list(RESULT_LABELS.values()), key="history_statuses")
    modes = mode_column.multiselect("Cấu hình trả lời", ["A", "B", "C"], key="history_modes")
    st.caption("Cấu hình và trạng thái được xét cùng nhau trên kết quả mới nhất của mỗi cấu hình.")
    start_column, end_column = st.columns(2)
    start_date = start_column.date_input("Từ ngày", value=None, format="DD/MM/YYYY", key="history_start_date")
    end_date = end_column.date_input("Đến ngày", value=None, format="DD/MM/YYYY", key="history_end_date")
    st.caption("Khoảng ngày tính theo thời điểm của lần lưu mới nhất trong nhóm, theo giờ trên máy.")
    st.button("Xóa bộ lọc", on_click=reset_filters,
              disabled=not (query.strip() or versions or statuses or modes or start_date or end_date))
    if start_date is not None and end_date is not None and start_date > end_date:
        st.warning("Ngày bắt đầu cần bằng hoặc trước ngày kết thúc.")
        return
    entries = filter_history(history["entries"], query, versions, [status_keys[label] for label in statuses],
                             modes=modes, start_date=start_date, end_date=end_date)
    match = find_history_run(entries, query)
    target_run_id = match[1]["run_id"] if match else ""
    st.caption(f"Tìm thấy {len(entries)}/{len(history['entries'])} lượt hỏi.")
    signature = (history_search_key(query), target_run_id, tuple(sorted(versions)),
                 tuple(sorted(statuses)), tuple(sorted(modes)), start_date, end_date)
    if st.session_state.get("history_filter_signature") != signature:
        st.session_state["history_filter_signature"] = signature
        st.session_state["history_page"] = 1
        clear_history_selection()
    if not entries:
        st.info("Không có câu hỏi khớp các bộ lọc đang chọn.")
        return
    st.download_button("Tải danh sách đã lọc (.csv)", data=lambda: render_history_csv(entries),
                       file_name="lich-su-hoi-dap.csv", mime="text/csv", on_click="ignore")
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
    if _pilot_entry(entry):
        st.caption("Thư viện chuẩn Python 3.10 – 3.12" if entry["records"][0]["config"].get("stdlib_312")
                   else "Kho rút gọn Python 3.10 – 3.12")
    st.caption("Python " + (", ".join(entry["versions"]) or "chưa chọn"))
    if entry["requested_mode"] != DOCUMENTATION_MODE:
        st.caption("Tìm kiếm · " + saved_mode(entry["records"][0]))
    st.button("Đưa câu hỏi vào biểu mẫu", on_click=prepare_question, args=(entry,))
    show_result_download(entry["records"], pending_verification=entry["pending_verification"])
    if entry["pending_verification"]:
        st.warning(PENDING_VERIFICATION)
    for record in entry["records"]:
        show_record(record, matches_run_id=record["run_id"] == target_run_id)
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
        open_attempts = bool(match and match[1] not in entry["records"])
        attempts_key = f"history_attempts_{entry['id']}_{target_run_id}"
        with st.expander("Các lần đã lưu của câu hỏi này", expanded=open_attempts, key=attempts_key):
            attempts = {f"{number}. {record_time(r['created_at'])} · {r['mode']} · {RESULT_LABELS[r['status']]}": r
                        for number, r in enumerate(reversed(entry["attempts"]), 1)}
            index = next((i for i, r in enumerate(attempts.values()) if r["run_id"] == target_run_id), 0)
            chosen = st.selectbox("Lần đã lưu", list(attempts), index=index, key=attempts_key + "_selected")
            record = attempts[chosen]
            show_result_download([record], saved_attempt=True)
            if st.toggle("Đối chiếu hai lần đã lưu", key=attempts_key + "_compare"):
                show_attempt_comparison(attempts, chosen, key=attempts_key + "_other",
                                        target_run_id=target_run_id if open_attempts else "")
            else:
                show_record(record, matches_run_id=open_attempts and record["run_id"] == target_run_id)
