"""Display a version-filtered source lookup in either Streamlit view."""
import streamlit as st


def show_passages(result):
    if result["status"] != "ready":
        st.info(result["message"])
    elif not result["evidence"]:
        st.info("Không tìm được đoạn nguồn phù hợp trong ngân sách ngữ cảnh.")
    for passage in result["evidence"]:
        with st.expander(f"Python {passage['source_version']} · {passage['section']} · {passage['chunk_id']}"):
            st.text(passage["text"])
            st.link_button("Mở tài liệu gốc", passage["url"])
