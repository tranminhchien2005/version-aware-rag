import streamlit as st

from .api_compare_ui import show_comparison_312_result, show_comparison_claims
from ..compatibility.api_compare_312 import COMPARISON_APIS
from ..core.common import load_config, load_environment, redact
from ..generation.llm_client import GeminiClient
from ..retrieval.qa312 import MODULES, answer, load_library, lookup
from ..compatibility.qa_compare_312 import answer_comparison, lookup_comparison
from .source_ui import show_passages
from .guide import show_intro


_OFFLINE = "Tra cứu nguồn offline"
_VERIFIED = "Trả lời và kiểm chứng bằng Gemini"


def show_qa312():
    show_intro("Hỏi đáp Python 3.12", "Đọc tài liệu của 6 thư viện trong Python 3.12 hoặc đối chiếu một số thay đổi từ 3.11.",
               steps=("Chọn **Python 3.12** rồi nhập “Làm sao chia iterable thành từng nhóm?”",
                      "Giữ **Tra cứu nguồn offline**, nhấn **Tra cứu** và mở đoạn về `itertools.batched`.",
                      "Nếu cần lời giải thích tiếng Việt, chọn **Trả lời và kiểm chứng bằng Gemini** rồi gửi lại."),
               tip="Đang nâng cấp? Chọn **Python 3.11 và 3.12**, mở **API được hỗ trợ** rồi hỏi về một mục trong danh sách.")
    selection = st.selectbox("Phiên bản tài liệu", ("Python 3.12", "Python 3.11 và 3.12"))
    if selection == "Python 3.11 và 3.12":
        _show_comparison()
        return
    st.caption("Các thư viện có thể tra cứu · " + ", ".join(MODULES))
    with st.form("qa312"):
        question = st.text_area("Câu hỏi", placeholder="Làm sao giữ nguyên chữ có dấu khi xuất JSON?")
        mode = st.radio("Cách trả lời", (_OFFLINE, _VERIFIED))
        submitted = st.form_submit_button("Tra cứu", type="primary")
    if submitted:
        st.session_state.pop("qa312_result", None)
        try:
            evidence = lookup(question, load_library())
            claims = None
            st.session_state["qa312_result"] = question, evidence, claims
            if evidence and mode == _VERIFIED:
                load_environment()
                with st.spinner("Đang tạo và kiểm chứng câu trả lời…"):
                    claims = answer(question, evidence, GeminiClient(load_config()))
            st.session_state["qa312_result"] = question, evidence, claims
        except Exception as exc:
            st.error(redact(str(exc)))
    if result := st.session_state.get("qa312_result"):
        question, evidence, claims = result
        st.write(question)
        if claims == []:
            st.info("Chưa đủ bằng chứng để trả lời đầy đủ câu hỏi.")
        urls = {row["chunk_id"]: row["url"] for row in evidence}
        for claim in claims or []:
            st.text(claim["text"])
            st.markdown(" · ".join(f"[{cid}]({urls[cid]})" for cid in claim["evidence_ids"]))
        show_passages({"status": "ready", "evidence": evidence})


def _show_comparison():
    with st.expander("API được hỗ trợ"):
        st.write(", ".join(COMPARISON_APIS))
    with st.form("qa_compare_312"):
        question = st.text_area("Câu hỏi", placeholder="Nâng lên Python 3.12 thì thay imp.find_module bằng gì?")
        mode = st.radio("Cách trả lời", (_OFFLINE, _VERIFIED))
        submitted = st.form_submit_button("Đối chiếu", type="primary")
    if submitted:
        st.session_state.pop("qa_compare_312_result", None)
        try:
            comparison = lookup_comparison(question)
            st.session_state["qa_compare_312_result"] = question, comparison, None
            if mode == _VERIFIED:
                load_environment()
                with st.spinner("Đang đối chiếu và kiểm chứng hai phiên bản…"):
                    claims = answer_comparison(question, comparison, GeminiClient(load_config()))
                st.session_state["qa_compare_312_result"] = question, comparison, claims
        except Exception as exc:
            st.error(redact(str(exc)))
    if result := st.session_state.get("qa_compare_312_result"):
        question, comparison, claims = result
        st.write(question)
        if claims:
            show_comparison_claims(comparison, claims)
        elif claims == []:
            st.info("Chưa có câu trả lời được kiểm chứng cho cả hai phiên bản.")
        with st.expander("Đối chiếu tài liệu", expanded=not claims):
            show_comparison_312_result(comparison)
