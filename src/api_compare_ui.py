"""Side-by-side source comparison in the Streamlit app."""
import streamlit as st

from .api_compare import compare_api
from .common import VERSIONS, redact
from .evidence import chunk_body


def show_excerpt(paragraph, urls):
    st.text(paragraph["text"])
    st.markdown(" · ".join(f"[{cid}]({urls[cid]})" for cid in paragraph["ids"]))


def show_api_compare(get_retriever):
    st.title("So sánh API")
    with st.form("compare_api_form"):
        name = st.text_input("Tên API Python", value="sqlite3.threadsafety")
        submitted = st.form_submit_button("So sánh 3.10 và 3.11", type="primary")
    if submitted:
        st.session_state.pop("api_comparison", None)
        try:
            with st.spinner("Đang đối chiếu tài liệu…"):
                st.session_state["api_comparison"] = compare_api(name, get_retriever)
        except Exception as exc:
            st.error(redact(str(exc)))
    result = st.session_state.get("api_comparison")
    if not result:
        return

    st.subheader(result["symbol"])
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
    elif result["status"] == "identical":
        st.info("Văn bản định nghĩa đã đối chiếu giống nhau ở hai phiên bản.")
    elif result["status"] == "unaligned":
        st.info("Đã tìm được nguồn ở cả hai bản nhưng chưa ghép được hai phần định nghĩa liền mạch.")
    for column, version in zip(st.columns(2), VERSIONS):
        with column:
            st.subheader(f"Python {version}")
            sources = result["sources"][version]
            if not sources:
                st.info(f"Chưa tìm được nguồn cho {result['symbol']} trong chỉ mục Python {version}.")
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
