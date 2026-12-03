"""Streamlit view for local, source-backed compatibility checks."""
import io
import json
import platform
import tokenize

import streamlit as st

from .common import ROOT, VERSIONS, redact
from .compatibility import scan_compatibility_targets
from .compatibility_rules import RULES, TARGETS
from .retrieve import lookup_sources
from .source_ui import show_passages


def show_scanner(get_retriever):
    st.title("Kiểm tra tương thích API Python")
    st.caption(f"{len(RULES)} quy tắc cho Python 3.10–3.12. "
               "Quét mã nguồn tại chỗ, không chạy mã và không cần khóa Gemini.")
    all_versions = "So sánh 3 phiên bản"
    selection = st.selectbox("Python đích", (*TARGETS, all_versions), index=1)
    uploaded = st.file_uploader("Chọn tệp Python hoặc sửa ví dụ bên dưới", type=["py"])
    if uploaded is None:
        filename = st.selectbox("Ví dụ", ["rglob_case.py", "version_changes.py", "removed_apis.py"])
        sample = ROOT / "examples/compatibility" / filename
        source = st.text_area("Mã Python", value=sample.read_text(encoding="utf-8"),
                              height=300, key=f"compatibility_source_{filename}")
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
        targets = TARGETS if selection == all_versions else (selection,)
        by_version = scan_compatibility_targets(source, targets)
    except (SyntaxError, ValueError, RecursionError) as exc:
        st.error(f"Không phân tích được mã nguồn. {exc}")
        return

    report = {"rule_count": len(RULES), "filename": filename, "parser_version": platform.python_version(),
              "notice": "Quét tĩnh theo phiên bản đích. Điều kiện chưa xác định được quét ở cả hai nhánh."}
    if selection == all_versions:
        for column, (version, rows) in zip(st.columns(len(targets)), by_version.items()):
            column.metric(f"Python {version} · cảnh báo", len(rows))
        target = st.radio("Xem chi tiết phiên bản", targets, horizontal=True)
        report["targets"] = [{"target_version": version, "finding_count": len(rows),
                              "findings": [f.to_dict() for f in rows]} for version, rows in by_version.items()]
    else:
        target = selection
        report.update(target_version=target, findings=[f.to_dict() for f in by_version[target]])
    findings = by_version[target]
    if not findings:
        st.info(f"Không phát hiện vấn đề trong {len(RULES)} quy tắc đã kiểm tra cho Python {target}.")
    for finding in findings:
        st.warning(f"{filename} · dòng {finding.line}, cột {finding.column} — {finding.message}")
        st.code(finding.expression, language="python")
        st.write(finding.suggestion)
        st.markdown(f"[Đối chiếu tài liệu Python: {finding.symbol}]({finding.documentation_url})")
        version = finding.minimum_version if finding.minimum_version in VERSIONS else target
        if finding.removed_in:
            version = TARGETS[TARGETS.index(finding.removed_in) - 1]
        if version in VERSIONS and st.button(
                f"Tra cứu {finding.symbol} trong tài liệu Python {version}",
                key=f"sources_{finding.rule_id}_{finding.line}_{finding.column}_{version}"):
            try:
                result = lookup_sources(f"{finding.symbol} trong Python {version}", [version], "B", get_retriever)
            except Exception as exc:
                st.error(redact(str(exc)))
            else:
                show_passages(result)
    st.download_button("Tải kết quả JSON", data=json.dumps(report, ensure_ascii=False, indent=2),
                       file_name="compatibility.json", mime="application/json")
    with st.expander("Phạm vi kiểm tra và tài liệu"):
        st.caption("Bộ quét xét sys.version_info, hasattr trên API đã biết và import dự phòng gán cùng tên. "
                   "Quy tắc import giả định thư viện chuẩn của phiên bản đích và gói dự phòng đã cài. "
                   "Điều kiện chưa xác định vẫn được quét ở cả hai nhánh. Với kiểu đối số, bộ quét nhận diện "
                   "giá trị viết trực tiếp, một số hàm tạo có sẵn và phép gán đơn giản trong cùng phạm vi. "
                   "Import động và đối số bên trong *args hoặc **kwargs nằm ngoài phạm vi phân tích. "
                   "Cú pháp phải được phiên bản Python đang chạy ứng dụng phân tích được.")
        for rule in RULES:
            parameters = ", ".join(rule.parameters) or rule.keyword
            subject = f"{rule.symbol} ({parameters})" if parameters else rule.symbol
            if rule.rejected_types:
                boundary = f"đổi kiểu đối số từ Python {rule.removed_in}"
            elif rule.removed_in:
                boundary = f"gỡ từ Python {rule.removed_in}"
            else:
                boundary = f"từ Python {rule.minimum_version}"
            st.markdown(f"- [{subject}]({rule.documentation_url}) · {boundary}")
