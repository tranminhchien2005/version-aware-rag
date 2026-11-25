"""Streamlit view for the first compatibility check."""
import io
import tokenize

import streamlit as st

from .common import ROOT
from .compatibility import RGLOB_DOC, TARGETS, scan_rglob


def show_scanner():
    st.title("Kiểm tra tương thích API Python")
    st.caption("Phạm vi hiện tại gồm tham số case_sensitive của pathlib.Path.rglob. "
               "Bộ quét đọc mã nguồn và nhận diện các lệnh tạo Path trực tiếp hoặc gán qua biến.")
    target = st.selectbox("Python đích", TARGETS, index=1)
    uploaded = st.file_uploader("Chọn tệp Python hoặc sửa ví dụ bên dưới", type=["py"])
    if uploaded is None:
        filename = "rglob_case.py"
        sample = ROOT / "examples/compatibility" / filename
        source = st.text_area("Mã Python", value=sample.read_text(encoding="utf-8"), height=300)
    else:
        filename = uploaded.name
        raw = uploaded.getvalue()
        try:
            encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            source = raw.decode(encoding)
        except (SyntaxError, UnicodeError) as exc:
            st.error(f"Không đọc được bảng mã của tệp. {exc}")
            return

    if not source.strip():
        st.info("Nhập mã Python để kiểm tra.")
        return
    try:
        calls = scan_rglob(source, target)
    except (SyntaxError, ValueError, RecursionError) as exc:
        st.error(f"Không phân tích được mã nguồn. {exc}")
        return

    if not calls:
        st.info(f"Không phát hiện lời gọi Path.rglob dùng case_sensitive không tương thích với Python {target}.")
        return
    for line, expression in calls:
        st.warning(f"{filename} · dòng {line} — Path.rglob nhận tham số case_sensitive từ Python 3.12. "
                   f"Lời gọi này sẽ gây TypeError nếu chạy trên Python {target}.")
        st.code(expression, language="python")
    st.markdown(f"[Đối chiếu ghi chú thay đổi của Path.rglob trong tài liệu Python]({RGLOB_DOC})")
