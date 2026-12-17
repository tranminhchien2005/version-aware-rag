"""Short, task-specific guidance. Selecting an example never submits the form."""
from pathlib import Path

import streamlit as st


MODE_NAMES = {"A": "Kho chung", "B": "Lọc phiên bản", "C": "Lọc và kiểm chứng"}
MODES_HELP = (
    "**B · Lọc phiên bản** tìm nguồn phù hợp với phiên bản bạn chọn. Dùng B cho câu hỏi thông thường.\n\n"
    "**C · Lọc và kiểm chứng** kiểm tra từng ý của B với nguồn. C có thể từ chối trả lời nếu thiếu căn cứ.\n\n"
    "**A · Kho chung** tìm trong cả kho. Dùng A để xem kết quả khác thế nào khi bỏ bộ lọc phiên bản."
)

_TASKS = {
    "Hỏi đáp tài liệu": "Nhận câu trả lời tiếng Việt kèm nguồn.",
    "Tra cứu nguồn": "Đọc tài liệu gốc mà không cần Gemini.",
    "So sánh API": "Xem hàm hoặc thuộc tính nào đã thay đổi.",
    "Kiểm tra tương thích": "Tìm dòng mã có thể gặp lỗi khi đổi phiên bản.",
    "Hỏi đáp Python 3.12": "Tra cứu một số thư viện của 3.12 hoặc đối chiếu với 3.11.",
    "Lịch sử hỏi đáp": "Tìm và dùng lại câu hỏi đã lưu trên máy.",
}

_COMPARE = "So sánh 3.10 và 3.11"
_EXAMPLES = (
    ("Python 3.11", "tomllib.loads trả về kiểu dữ liệu gì?", "tomllib.loads", "3.11"),
    ("Python 3.10", "Làm sao đổi chuỗi JSON thành đối tượng Python?",
     "Chuyển chuỗi JSON thành đối tượng Python", "3.10"),
    ("3.10 và 3.11", "math.cbrt được thêm ở phiên bản Python nào?", "math.cbrt", _COMPARE),
)


def apply_theme():
    st.html("<style>" + Path(__file__).with_name("app.css").read_text(encoding="utf-8") + "</style>")


def _main_menu():
    st.sidebar.radio("Chức năng chính", list(_TASKS), key="app_view")


def show_navigation(cloud):
    home = st.Page(_main_menu, title="Hỏi đáp tài liệu Python", default=True)
    demo = st.Page("pages/1_Nhat_ky_demo.py", title="Nhật ký demo",
                   icon=":material/history_edu:", url_path="Nhat_ky_demo")
    results = st.Page("pages/2_Ket_qua_thuc_nghiem.py", title="Kết quả thực nghiệm",
                      icon=":material/bar_chart:", url_path="Ket_qua_thuc_nghiem")
    page = st.navigation([home, demo, results], position="hidden")
    if not page.url_path:
        apply_theme()
        page.run()
    with st.sidebar:
        if page.url_path:
            st.page_link(home, label="Về chức năng chính", icon=":material/arrow_back:")
        st.divider()
        st.markdown("**Nghiên cứu và đánh giá**")
        st.page_link(demo, help="Xem một lượt hỏi đáp đã ghi lại và nguồn của từng ý.")
        st.page_link(results, help="Đọc điểm P0, P1.4 và xem lại 24 câu hỏi ngày 24/11.")
        st.divider()
        with st.popover("Hướng dẫn sử dụng", icon=":material/help_outline:", use_container_width=True):
            st.markdown("**Lần đầu sử dụng**")
            st.markdown("Mở **Tra cứu nguồn**, chọn mẫu **Python 3.11** rồi nhấn **Tra cứu**. "
                        "Mở một đoạn kết quả để đọc định nghĩa `tomllib.loads`.")
            st.divider()
            st.markdown("**Chọn chức năng ở thanh bên**")
            for title, detail in _TASKS.items():
                if cloud and title == "Lịch sử hỏi đáp":
                    detail = "Bản công khai chỉ giữ kết quả trong phiên. Xem ví dụ đã lưu ở trang Nhật ký demo."
                st.markdown(f"**{title}** · {detail}")
            st.divider()
            st.markdown("**Nhật ký demo** minh họa một câu hỏi đã lưu. **Kết quả thực nghiệm** "
                        "so sánh điểm trên nhiều câu. Cả hai đều dùng dữ liệu có sẵn.")
    if page.url_path:
        page.run()
        st.stop()
    return st.session_state["app_view"]


def show_intro(title, instruction, *, steps, tip):
    """Keep the short walkthrough reachable even when the sidebar is collapsed."""
    with st.container(key="query_intro"):
        with st.container(key="intro_summary"):
            st.title(title, anchor=False)
            st.markdown(instruction)
        with st.popover("Cách dùng", icon=":material/help_outline:"):
            st.markdown(f"**{title}**")
            for number, step in enumerate(steps, 1):
                st.markdown(f"**{number}.** {step}")
            st.divider()
            st.markdown(tip)


def _fill_example(question, version):
    st.session_state["question_text"] = question
    st.session_state["requested_version"] = version


def _open_sources(question, version):
    st.session_state["app_view"] = "Tra cứu nguồn"
    st.session_state.pop("source_lookup", None)
    _fill_example(question, version)


def offer_sources(question, version, *, sample=False):
    label = "Thử tra cứu tomllib.loads không cần Gemini" if sample else "Chuyển câu hỏi này sang Tra cứu nguồn"
    st.button(label, icon=":material/menu_book:", on_click=_open_sources, args=(question, version),
              key="open_source_form", help="Chỉ điền biểu mẫu. Nhấn Tra cứu khi bạn muốn tìm tài liệu.")


def _reset_query(sources_only):
    _fill_example("", "Chưa chọn")
    for key in (("source_lookup",) if sources_only else ("records", "b_drafts")):
        st.session_state.pop(key, None)


def show_new_query(sources_only):
    st.button("Tra cứu mới" if sources_only else "Câu hỏi mới", key="new_query", icon=":material/add:",
              help="Làm trống biểu mẫu và đóng kết quả đang xem để chọn lại ví dụ. Lịch sử đã lưu vẫn được giữ.",
              on_click=_reset_query, args=(sources_only,))


def show_examples(sources_only):
    with st.container(key="sample_queries"):
        st.markdown("**Thử một ví dụ** · Chọn để điền cả câu hỏi và phiên bản. Bạn có thể sửa trước khi gửi.")
        for column, (label, question, source, version) in zip(st.columns(3), _EXAMPLES):
            text = source if sources_only else question
            column.button(f"**{label}**  \n{text}", key=f"example_{version}", on_click=_fill_example,
                          args=(text, version), use_container_width=True)
    if not sources_only:
        offer_sources("tomllib.loads", "3.11", sample=True)
