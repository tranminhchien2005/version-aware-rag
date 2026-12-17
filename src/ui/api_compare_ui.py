"""Side-by-side source comparison in the Streamlit app."""
import streamlit as st

from ..compatibility.api_compare import compare_api
from ..compatibility.api_compare_312 import COMPARISON_APIS, compare_api_312
from ..core.common import VERSIONS, redact
from ..verification.evidence import chunk_body
from .source_ui import show_excerpt
from .guide import show_intro


_INITIAL_PAIR = "3.10 và 3.11"
_NEW_PAIR = "3.11 và 3.12"


def show_api_compare(get_index):
    show_intro("So sánh API", "Xem một hàm hoặc thuộc tính thay đổi thế nào giữa hai phiên bản Python.",
               steps=("Giữ **3.10 và 3.11** để thử ví dụ có sẵn.",
                      "Nhấn **So sánh 3.10 và 3.11** với tên hàm `math.cbrt`.",
                      "Đọc kết luận và mở đoạn tài liệu xác nhận hàm được thêm từ Python 3.11."),
               tip="Với **3.11 và 3.12**, chọn một mục trong danh sách đã hỗ trợ. "
                   "Văn bản thay đổi chưa chắc có nghĩa là cách gọi hàm đã thay đổi.")
    if st.selectbox("Phiên bản đối chiếu", (_INITIAL_PAIR, _NEW_PAIR), key="api_compare_versions") == _NEW_PAIR:
        _show_comparison_312()
        return

    with st.form("compare_api_form"):
        name = st.text_input("Tên hàm hoặc thuộc tính", value="math.cbrt",
                             help="Thử inspect.getargspec để xem hàm bị gỡ hoặc sqlite3.threadsafety để xem nội dung thay đổi.")
        submitted = st.form_submit_button("So sánh 3.10 và 3.11", type="primary")
    if submitted:
        st.session_state.pop("api_comparison", None)
        try:
            with st.spinner("Đang đối chiếu tài liệu…"):
                st.session_state["api_comparison"] = compare_api(name, get_index)
        except Exception as exc:
            st.error(redact(str(exc)))
    result = st.session_state.get("api_comparison")
    if not result:
        return

    st.subheader(result["symbol"])
    status = result["status"]
    lifecycle = result.get("lifecycle")
    changes = result["changes"]
    selected = None
    if changes:
        urls = {c["chunk_id"]: c["url"] for c in result["sources"]["3.11"]}
        notes = [p for change in changes for p in change["3.11"]
                 if p["text"].startswith(("Changed in version 3.11:", "New in version 3.11",
                                          "Deprecated since version 3.11"))]
        if notes:
            st.markdown("**Ghi chú thay đổi trong tài liệu Python 3.11**")
            for note in notes:
                show_excerpt(note, urls)
        selected = st.selectbox("Khác biệt trong văn bản tài liệu", range(len(changes)),
                                format_func=lambda i: f"Phần {i + 1} / {len(changes)}",
                                key="api_diff_" + result["symbol"])
    elif lifecycle:
        action = "Được thêm từ" if status == "added" else "Đã bị gỡ ở"
        st.info(f"{action} Python {lifecycle['version']} theo tài liệu chính thức.")
    elif status == "identical":
        st.info("Văn bản định nghĩa đã đối chiếu giống nhau ở hai phiên bản.")
    elif status == "unaligned":
        st.info("Đã tìm được nguồn ở cả hai bản nhưng chưa ghép được hai phần định nghĩa liền mạch.")
    else:
        st.info("Chưa đủ nguồn để kết luận API được thêm hay bị gỡ.")
    for column, version in zip(st.columns(2), VERSIONS):
        with column:
            st.subheader(f"Python {version}")
            sources = result["sources"][version]
            if lifecycle and version == lifecycle["version"]:
                st.markdown("**Đoạn tài liệu xác nhận**")
                for paragraph in lifecycle["evidence"]:
                    show_excerpt(paragraph, lifecycle["urls"])
            if not sources:
                if status == "added":
                    st.caption(f"API xuất hiện từ Python {lifecycle['version']}.")
                elif not lifecycle or version != lifecycle["version"]:
                    st.caption(f"Chưa tìm được đoạn định nghĩa trong chỉ mục Python {version}.")
                continue
            if selected is not None:
                excerpts = changes[selected][version]
                if not excerpts:
                    st.caption("Phần khác biệt này chỉ có văn bản ở cột bên cạnh.")
                urls = {c["chunk_id"]: c["url"] for c in sources}
                for p in excerpts:
                    show_excerpt(p, urls)
            with st.expander(f"Nguồn đã tìm thấy ({len(sources)} đoạn)", expanded=selected is None):
                for c in sources:
                    st.text(chunk_body(c))
                    st.markdown(f"[{c['chunk_id']}]({c['url']})")


def _show_comparison_312():
    with st.form("compare_api_312_form"):
        symbol = st.selectbox("API được hỗ trợ", COMPARISON_APIS)
        submitted = st.form_submit_button("So sánh 3.11 và 3.12", type="primary")
    if submitted:
        st.session_state.pop("api_comparison_312", None)
        try:
            st.session_state["api_comparison_312"] = compare_api_312(symbol)
        except (OSError, ValueError) as exc:
            st.error(redact(str(exc)))
    result = st.session_state.get("api_comparison_312")
    if result and result["symbol"] == symbol:
        show_comparison_312_result(result)


def show_comparison_312_result(result):
    st.subheader(result["symbol"])
    st.info(result["summary"])
    for column, (version, source) in zip(st.columns(2), result["sources"].items()):
        with column:
            st.subheader(f"Python {version}")
            _show_comparison_source(source)
    st.markdown("**Gợi ý xử lý**")
    st.write(result["suggestion"])
    if result["references"]:
        with st.expander("Tài liệu API thay thế"):
            for source in result["references"]:
                _show_comparison_source(source)


def _show_comparison_source(source):
    st.caption(source["section"])
    st.text(source["text"])
    st.markdown(f"[{source['chunk_id']}]({source['url']})")


def show_comparison_claims(result, claims):
    sources = list(result["sources"].values()) + result["references"]
    urls = {row["chunk_id"]: row["url"] for row in sources}
    for column, version in zip(st.columns(2), result["sources"], strict=True):
        with column:
            st.subheader(f"Python {version}")
            for claim in claims:
                if claim["applies_to"] == [version]:
                    st.text(claim["text"])
                    st.markdown(" · ".join(f"[{cid}]({urls[cid]})" for cid in claim["evidence_ids"]))
