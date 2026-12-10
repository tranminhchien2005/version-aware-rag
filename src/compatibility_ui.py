"""Streamlit view for local, source-backed compatibility checks."""
import json
from pathlib import PurePosixPath
import platform

import streamlit as st

from .api_compare_312 import COMPARISON_APIS, compare_api_312
from .api_compare_ui import show_comparison_312_result, show_comparison_claims
from .common import ROOT, VERSIONS, digest, load_config, load_environment, redact
from .compatibility_archives import MAX_ARCHIVE_MIB, preview_archive_patch, scan_uploads
from .compatibility_explain import RULE_SOURCES, compatibility_context, generate_compatibility_explanation
from .compatibility_report import CHANGE_LABELS, CompatibilityReport
from .compatibility_patch import IMP_RULE, PATCH_RULES, imp_question_operations, preview_file_patch, preview_patch
from .compatibility_rules import RULES, TARGETS
from .llm_client import GeminiClient
from .qa_compare_312 import answer_comparison
from .retrieve import lookup_sources
from .source_ui import show_passages


def show_scanner(get_retriever):
    st.title("Kiểm tra tương thích Python")
    st.caption(f"{len(RULES)} quy tắc API và cú pháp cho Python 3.10–3.12. "
               f"Bộ phân tích đang chạy trên Python {platform.python_version()}.")
    all_versions = "So sánh 3 phiên bản"
    migration = "So sánh khi đổi phiên bản"
    selection = st.selectbox("Python đích", (*TARGETS, all_versions, migration), index=1)
    target = "all" if selection == all_versions else selection
    baseline = None
    if selection == migration:
        current, next_version = st.columns(2)
        baseline = current.selectbox("Phiên bản hiện tại", TARGETS, key="compatibility_baseline")
        target = next_version.selectbox("Phiên bản dự kiến", [version for version in TARGETS if version != baseline],
                                        key="compatibility_migration_target")
    uploaded = st.file_uploader("Chọn tệp Python hoặc ZIP mã nguồn", type=["py", "zip"],
                                accept_multiple_files=True, max_upload_size=MAX_ARCHIVE_MIB,
                                help="Tối đa 200 tệp Python, 1 MiB mỗi tệp và 20 MiB mã nguồn mỗi lượt.")
    if uploaded:
        _show_upload_report(uploaded, target, get_retriever, baseline=baseline)
    else:
        _show_example(target, get_retriever, baseline=baseline)
    _show_scope()


def _show_example(target, get_retriever, *, baseline):
    filename = st.selectbox("Ví dụ", ["rglob_case.py", "version_changes.py", "removed_apis.py", "syntax_versions.py"])
    sample = ROOT / "examples/compatibility" / filename
    source = st.text_area("Mã Python", value=sample.read_text(encoding="utf-8"),
                          height=300, key=f"compatibility_source_{filename}")
    if not source.strip():
        st.info("Nhập mã Python để kiểm tra.")
        return
    scan = CompatibilityReport(target, baseline=baseline)
    scan.add_file(filename, lambda: source)
    report = scan.to_dict()
    if report["errors"]:
        st.error(f"Không phân tích được mã nguồn. {report['errors'][0]['message']}")
        return
    if comparison := report.get("comparison"):
        _show_comparison(comparison, get_retriever, {filename: source})
        _download_report(report)
        return

    # Keep the original download shape for editor-based single and matrix scans.
    download = {key: report[key] for key in ("rule_count", "parser_version", "notice")}
    download["filename"] = filename
    versions = [{"target_version": row["target_version"], "finding_count": row["finding_count"],
                 "findings": row["files"][0]["findings"]} for row in report.get("targets", [report])]
    if target == "all":
        download["targets"] = versions
        detail = _select_version(versions)
    else:
        detail = versions[0]
        download.update(target_version=target, findings=detail["findings"])
    _show_findings(filename, detail["findings"], detail["target_version"], get_retriever, source)
    _download_report(download)


def _select_version(versions):
    by_target = {row["target_version"]: row for row in versions}
    for column, (target, row) in zip(st.columns(len(by_target)), by_target.items()):
        column.metric(f"Python {target} · cảnh báo", row["finding_count"])
    target = st.radio("Xem chi tiết phiên bản", list(by_target), horizontal=True)
    return by_target[target]


def _show_upload_report(uploaded, target, get_retriever, *, baseline):
    sources = {}
    archive_members = {}
    report = scan_uploads(((item.name, item.getvalue()) for item in uploaded), target, baseline=baseline, sources=sources,
                          archive_members=archive_members)
    st.caption(f"Đã quét {report['files_scanned']} tệp Python.")
    if report["files_scanned"]:
        if comparison := report.get("comparison"):
            target_files = {row["path"]: row["introduced"] + row["persistent"] for row in comparison["files"]}
            _show_archive_patches(archive_members, target_files, report["errors"], comparison["target_version"])
            _show_comparison(comparison, get_retriever, sources)
        else:
            detail = _select_version(report["targets"]) if target == "all" else report
            files = {row["path"]: row["findings"] for row in detail["files"]}
            _show_archive_patches(archive_members, files, report["errors"], detail["target_version"])
            _show_files(files, detail["target_version"], get_retriever,
                        key="compatibility_upload_detail_file", sources=sources)
    if report["errors"]:
        with st.expander(f"Lỗi quét ({len(report['errors'])})", expanded=not report["files_scanned"]):
            for error in report["errors"]:
                line = f" · dòng {error['line']}" if error.get("line") else ""
                st.error(f"{error['path']}{line} — {error['message']}")
    if baseline is None and report["files_scanned"] and len(uploaded) == 1 and uploaded[0].name.lower().endswith(".py"):
        # Preserve the original download fields for consumers of single-file reports.
        report["filename"] = uploaded[0].name
        for row in report.get("targets", [report]):
            row["findings"] = row["files"][0]["findings"]
    _download_report(report)


def _show_archive_patches(archives, files, errors, target):
    if target != "3.12":
        return
    candidates = [name for name, members in archives.items()
                  if any(finding["rule_id"] in PATCH_RULES for path in members
                         for finding in files.get(f"{name}!/{path}", ()))]
    if not candidates or not st.checkbox("Xem trước bản vá gộp cho ZIP", key="patch_archive_preview"):
        return
    name = (st.selectbox("ZIP cần xem bản vá", candidates, key="patch_archive_selection")
            if len(candidates) > 1 else candidates[0])
    preview = preview_archive_patch(name, archives[name], files, errors, target)
    if not preview:
        st.info(f"Chưa có bản vá xác minh được cho {name}.")
        return
    st.caption(f"{name} · {preview.files_changed} tệp có bản vá · "
               f"Số cảnh báo Python {target} giảm từ {preview.before_count} xuống {preview.after_count}.")
    st.code(preview.display_diff, language="diff")
    st.download_button("Tải bản vá ZIP .diff", data=preview.diff, file_name=f"{name}.diff",
                       mime="text/x-diff", key="patch_archive_download_" + digest(name))


def _show_comparison(comparison, get_retriever, sources):
    for column, (status, label) in zip(st.columns(len(CHANGE_LABELS)), CHANGE_LABELS.items()):
        column.metric(label, comparison["counts"][status])
    status = st.radio("Xem cảnh báo", list(CHANGE_LABELS), format_func=CHANGE_LABELS.get, horizontal=True)
    files = {row["path"]: row[status] for row in comparison["files"] if row[status]}
    if not files:
        st.info(f"Không có cảnh báo thuộc nhóm {CHANGE_LABELS[status].lower()}.")
        return
    version_key = "baseline_version" if status == "resolved" else "target_version"
    version = comparison[version_key]
    st.caption(f"Chi tiết cảnh báo ở Python {version}.")
    _show_files(files, version, get_retriever, key=f"compatibility_migration_file_{status}", sources=sources)


def _show_files(files, target, get_retriever, *, key, sources):
    filename = next(iter(files))
    if len(files) > 1:
        filename = st.selectbox("Xem kết quả theo tệp", list(files), key=key,
                                format_func=lambda path: f"{path} ({len(files[path])} phát hiện)")
    _show_findings(filename, files[filename], target, get_retriever, sources[filename])


def _show_findings(filename, findings, target, get_retriever, source):
    if not findings:
        st.info(f"Không phát hiện vấn đề trong {len(RULES)} quy tắc đã kiểm tra cho Python {target}.")
    if sum(finding["rule_id"] in PATCH_RULES for finding in findings) > 1:
        key = digest([filename, target])
        if st.checkbox("Xem trước bản vá cả tệp", key="patch_file_" + key):
            _show_patch_preview(preview_file_patch(source, target, filename), filename, target, "file_" + key)
    for finding in findings:
        symbol = finding["symbol"]
        line, column = finding["line"], finding["column"]
        st.warning(f"{filename} · dòng {line}, cột {column} — {finding['message']}")
        st.code(finding["expression"], language="python")
        st.write(finding["suggestion"])
        st.markdown(f"[Đối chiếu tài liệu Python: {symbol}]({finding['documentation_url']})")
        key = digest([filename, target, finding["rule_id"], line, column, finding["expression"]])
        if finding["rule_id"] in PATCH_RULES and st.checkbox("Xem trước bản vá", key="patch_" + key):
            _show_patch_preview(preview_patch(source, finding, target, filename), filename, target, key)
        if finding["category"] == "api":
            _show_source_lookup(finding, target, get_retriever, key)
        if finding["rule_id"] in RULE_SOURCES:
            _show_compatibility_explanation(finding, target, key, source)


def _show_patch_preview(preview, filename, target, key):
    if not preview:
        st.info("Chưa có bản vá cho cách viết này.")
        return
    st.code(preview.diff, language="diff")
    st.caption(f"Quét lại Python {target} trong bộ nhớ. Số cảnh báo trong tệp "
               f"giảm từ {preview.before_count} xuống {preview.after_count}.")
    basename = PurePosixPath(filename.replace("\\", "/")).name
    st.download_button("Tải bản vá .diff", data=preview.diff, file_name=f"{basename}.diff",
                       mime="text/x-diff", key="patch_download_" + key)


def _show_source_lookup(finding, target, get_retriever, key):
    symbol = finding["symbol"]
    minimum, removed = finding["minimum_version"], finding["removed_in"]
    version = minimum if minimum in VERSIONS else target
    if removed:
        version = TARGETS[TARGETS.index(removed) - 1]
    if version in VERSIONS and st.button(f"Tra cứu {symbol} trong tài liệu Python {version}",
                                        key="compatibility_source_" + key):
        try:
            result = lookup_sources(f"{symbol} trong Python {version}", [version], "B", get_retriever)
        except Exception as exc:
            st.error(redact(str(exc)))
        else:
            show_passages(result)


def _show_compatibility_explanation(finding, target, key, source):
    symbol = finding["symbol"]
    if symbol in COMPARISON_APIS and st.button("Đối chiếu để nâng cấp", key="compatibility_upgrade_" + key):
        st.session_state["compatibility_explanation_key"] = key
        st.session_state["compatibility_direct_compare"] = key
        st.session_state.pop("compatibility_upgrade_answer", None)
    if st.button("Giải thích với tài liệu Python 3.12", key="compatibility_explain_" + key):
        st.session_state["compatibility_explanation_key"] = key
        st.session_state.pop("compatibility_direct_compare", None)
        st.session_state.pop("compatibility_model_explanation", None)
    if st.session_state.get("compatibility_explanation_key") != key:
        return
    direct = st.session_state.get("compatibility_direct_compare") == key
    if direct and _show_upgrade_comparison(finding, key, source):
        return
    try:
        context = compatibility_context(finding["rule_id"], target)
    except (OSError, ValueError) as exc:
        st.error(redact(str(exc)))
        return
    if not direct and symbol in COMPARISON_APIS and st.checkbox(
            "Đối chiếu với Python 3.11", key="compatibility_compare_" + key):
        if _show_upgrade_comparison(finding, key, source):
            return
    show_passages(context)
    answer_key = (key, context["snapshot_id"])
    if st.button("Hỏi Gemini về cảnh báo", key="compatibility_model_" + key):
        st.session_state.pop("compatibility_model_explanation", None)
        try:
            load_environment()
            with st.spinner("Đang tạo và kiểm chứng giải thích..."):
                claims = generate_compatibility_explanation(context, GeminiClient(load_config()))
        except Exception as exc:
            st.error(redact(str(exc)))
        else:
            st.session_state["compatibility_model_explanation"] = {"key": answer_key, "claims": claims}
    saved = st.session_state.get("compatibility_model_explanation", {})
    if saved.get("key") != answer_key:
        return
    urls = {item["chunk_id"]: item["url"] for item in context["evidence"]}
    if not saved["claims"]:
        st.info("Chưa đủ căn cứ để công bố giải thích của Gemini.")
    for claim in saved["claims"]:
        st.text(claim["text"])
        st.markdown(" · ".join(f"[{cid}]({urls[cid]})" for cid in claim["evidence_ids"]))


def _show_upgrade_comparison(finding, key, source):
    symbol = finding["symbol"]
    try:
        comparison = compare_api_312(symbol)
    except (OSError, ValueError) as exc:
        st.error(redact(str(exc)))
        return False
    show_comparison_312_result(comparison)
    operations = imp_question_operations(source, finding) if finding["rule_id"] == IMP_RULE else ()
    subject = ", ".join(f"imp.{name}" for name in operations) or symbol
    if finding["minimum_version"]:
        question = f"Tham số case_sensitive của {subject} thay đổi thế nào giữa Python 3.11 và 3.12?"
    elif finding["removed_in"] == "3.12" and symbol == "random.randrange":
        question = f"{subject} xử lý đầu vào kiểu float, như 10.0 và 10.5, thế nào trong Python 3.11 và 3.12?"
    else:
        question = f"{subject} thay đổi thế nào từ Python 3.11 sang 3.12 và nên chuyển sang API nào?"
    st.caption(question)
    answer_key = (key, question, digest(comparison["snapshots"]))
    if st.button("Hỏi Gemini cách nâng cấp", key="compatibility_upgrade_model_" + key):
        st.session_state.pop("compatibility_upgrade_answer", None)
        try:
            load_environment()
            with st.spinner("Đang đối chiếu tài liệu và kiểm chứng hướng nâng cấp…"):
                claims = answer_comparison(question, comparison, GeminiClient(load_config()))
        except Exception as exc:
            st.error(redact(str(exc)))
        else:
            st.session_state["compatibility_upgrade_answer"] = {"key": answer_key, "claims": claims}
    saved = st.session_state.get("compatibility_upgrade_answer", {})
    if saved.get("key") == answer_key:
        if saved["claims"]:
            show_comparison_claims(comparison, saved["claims"])
        else:
            st.info("Chưa có hướng nâng cấp được kiểm chứng cho cả hai phiên bản.")
    return True


def _download_report(report):
    st.download_button("Tải kết quả JSON", data=json.dumps(report, ensure_ascii=False, indent=2),
                       file_name="compatibility.json", mime="application/json")


def _show_scope():
    with st.expander("Phạm vi kiểm tra và tài liệu"):
        st.caption("Bộ quét xét sys.version_info, hasattr trên API đã biết và import dự phòng gán cùng tên. "
                   "Quy tắc import giả định thư viện chuẩn của phiên bản đích và gói dự phòng đã cài. "
                   "Điều kiện chưa xác định vẫn được quét ở cả hai nhánh. Với kiểu đối số, bộ quét nhận diện "
                   "giá trị viết trực tiếp, một số hàm tạo có sẵn và phép gán đơn giản trong cùng phạm vi. "
                   "Import động và đối số bên trong *args hoặc **kwargs nằm ngoài phạm vi phân tích. "
                   "Quy tắc cú pháp áp dụng cho toàn tệp, kể cả nhánh không chạy trên phiên bản đích. "
                   "Tệp phải được bộ phân tích của phiên bản Python đang chạy ứng dụng đọc được.")
        for rule in RULES:
            parameters = ", ".join(rule.parameters) or rule.keyword
            subject = f"{rule.symbol} ({parameters})" if parameters else rule.symbol
            if rule.category == "syntax":
                boundary = f"cú pháp từ Python {rule.minimum_version}"
            elif rule.rejected_types:
                boundary = f"đổi kiểu đối số từ Python {rule.removed_in}"
            elif rule.removed_in:
                boundary = f"gỡ từ Python {rule.removed_in}"
            else:
                boundary = f"từ Python {rule.minimum_version}"
            st.markdown(f"- [{subject}]({rule.documentation_url}) · {boundary}")
