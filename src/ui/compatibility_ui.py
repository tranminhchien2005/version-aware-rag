"""Streamlit view for local, source-backed compatibility checks."""
import json
from pathlib import PurePosixPath
import platform

import streamlit as st
from .guide import show_intro

from ..compatibility.api_compare_312 import COMPARISON_APIS, compare_api_312
from .api_compare_ui import show_comparison_312_result, show_comparison_claims
from ..core.common import ROOT, VERSIONS, digest, load_config, load_environment, redact
from ..compatibility.compatibility_archives import (MAX_ARCHIVE_MIB, MAX_SOURCE_FILES, MAX_TOTAL_SOURCE_BYTES,
                                     preview_source_bundle, scan_uploads)
from ..compatibility.compatibility_explain import RULE_SOURCES, compatibility_context, generate_compatibility_explanation
from ..compatibility.compatibility_manual import render_manual_report
from ..compatibility.compatibility_patch import (IMP_RULE, PATCH_REASONS, PATCH_RULES, imp_question_operations, preview_file_patch,
                                  preview_patch)
from ..compatibility.compatibility_patch_check import check_uploaded_patch
from ..compatibility.compatibility_plan import load_patch_plan, match_patch_plan
from ..compatibility.compatibility_report import CHANGE_LABELS, CompatibilityReport
from ..compatibility.compatibility_rules import RULES, TARGETS
from ..compatibility.compatibility_trend import load_trend, warning_count
from ..generation.llm_client import GeminiClient
from ..compatibility.qa_compare_312 import answer_comparison
from ..retrieval.retrieve import lookup_sources
from .source_ui import show_passages


def show_scanner(get_retriever):
    show_intro("Kiểm tra tương thích Python", "Chọn phiên bản đích rồi dán mã hoặc tải tệp lên. "
               "Ứng dụng tự phân tích mã mà không chạy chương trình của bạn.",
               steps=("Chọn **3.11** ở mục **Python đích**, giữ ví dụ `rglob_case.py`.",
                      "Xem cảnh báo về tham số `case_sensitive` bên dưới phần mã. Đổi sang **3.12** để đối chiếu.",
                      "Với dự án của bạn, chọn **So sánh khi đổi phiên bản**, chọn hai bản rồi tải tệp Python hoặc ZIP lên."),
               tip="Không thấy cảnh báo chỉ có nghĩa là các quy tắc hiện có chưa phát hiện vấn đề. "
                   "Bạn vẫn nên chạy kiểm thử trên phiên bản đích.")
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
        _show_patch_check(uploaded=uploaded)
        _show_imported_patch_plan(uploaded=uploaded)
    else:
        _show_example(target, get_retriever, baseline=baseline)
    _show_warning_trend()
    st.caption(f"{len(RULES)} quy tắc API và cú pháp cho Python 3.10–3.12. "
               f"Bộ phân tích đang chạy trên Python {platform.python_version()}.")
    _show_scope()


def _show_example(target, get_retriever, *, baseline):
    filename = st.selectbox("Ví dụ", ["rglob_case.py", "version_changes.py", "removed_apis.py", "syntax_versions.py"])
    sample = ROOT / "examples/compatibility" / filename
    source = st.text_area("Mã Python", value=sample.read_text(encoding="utf-8"),
                          height=300, key=f"compatibility_source_{filename}")
    _show_patch_check(editor=(filename, source))
    _show_imported_patch_plan(editor=(filename, source))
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
        files = {row["path"]: row["introduced"] + row["persistent"] for row in comparison["files"]}
        _show_editor_patch(filename, source, files, comparison["target_version"])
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
    _show_editor_patch(filename, source, {filename: detail["findings"]}, detail["target_version"])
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
    archive_uploads = {}
    report = scan_uploads(((item.name, item.getvalue()) for item in uploaded), target, baseline=baseline, sources=sources,
                          archive_members=archive_members, archive_uploads=archive_uploads)
    st.caption(f"Đã quét {report['files_scanned']} tệp Python.")
    if report["files_scanned"]:
        if comparison := report.get("comparison"):
            files = {row["path"]: row["introduced"] + row["persistent"] for row in comparison["files"]}
            version = comparison["target_version"]
            _show_comparison(comparison, get_retriever, sources)
        else:
            detail = _select_version(report["targets"]) if target == "all" else report
            files = {row["path"]: row["findings"] for row in detail["files"]}
            version = detail["target_version"]
            _show_files(files, version, get_retriever, key="compatibility_upload_detail_file", sources=sources)
        _show_archive_patches(archive_members, archive_uploads, files, report["errors"], version)
        _show_loose_file_patch(uploaded, files, report["errors"], version)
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


def _show_patch_check(*, uploaded=(), editor=None):
    key = "compatibility_patch_check_result"
    with st.expander("Kiểm tra bản vá .diff"):
        patch = st.file_uploader("Tải tệp .diff", type=["diff"], max_upload_size=MAX_ARCHIVE_MIB,
                                 key="compatibility_patch_check_upload")
        if patch is None:
            st.session_state.pop(key, None)
            return
        if editor:
            base, source = editor
            st.caption(f"Dùng nội dung ô soạn thảo làm tệp `{base}` với mã hóa UTF-8.")
            inputs = (patch.file_id, base, digest(source))
        else:
            st.caption("Dùng một ZIP hoặc các tệp Python đã tải lên. Dùng ZIP nếu diff chứa đường dẫn thư mục.")
            inputs = (patch.file_id, tuple(item.file_id for item in uploaded))
        if st.button("Áp thử và quét lại", key="compatibility_patch_check_run"):
            with st.spinner("Đang kiểm tra bản vá cho Python 3.10–3.12…"):
                sources = ([(base, source.encode("utf-8"))] if editor else
                           [(item.name, item.getvalue()) for item in uploaded])
                st.session_state[key] = inputs, check_uploaded_patch(patch.name, patch.getvalue(), sources)
        cached = st.session_state.get(key)
        if cached and cached[0] == inputs:
            _show_patch_check_report(cached[1])


def _show_patch_check_report(report, *, key="compatibility_uploaded_patch_report"):
    if report["status"] == "passed":
        st.success("Diff áp được và lượt quét sau không có cảnh báo mới.")
    elif report["status"] == "regression":
        st.warning("Diff áp được và tạo cảnh báo tương thích mới.")
    else:
        stages = {"input": "Đọc đầu vào", "apply": "Áp diff", "before": "Quét trước", "after": "Quét sau"}
        for error in report["errors"]:
            st.error(f"{stages[error['stage']]} · {error['path']} · {error['message']}")
    if report["targets"]:
        st.caption(f"Đã quét {report['files_checked']} tệp Python · diff sửa {len(report['patched_files'])} tệp.")
        st.dataframe([{"Python": row["target_version"], "Trước": row["before_count"], "Sau": row["after_count"],
                       "Mới": len(row["introduced"]), "Đã xử lý": len(row["resolved"])}
                      for row in report["targets"]], hide_index=True)
        changes = [{"Python": row["target_version"], "Trạng thái": label, "Tệp": finding["path"],
                    "Dòng": finding["line"], "Quy tắc": finding["rule_id"]}
                   for row in report["targets"]
                   for status, label in (("introduced", "Mới"), ("resolved", "Đã xử lý"))
                   for finding in row[status]]
        if changes:
            st.caption("Cảnh báo thay đổi")
            st.dataframe(changes, hide_index=True)
    st.download_button("Tải kết quả kiểm tra diff", json.dumps(report, ensure_ascii=False, indent=2),
                       file_name="compatibility-patch-check.json", mime="application/json", key=key)


def _show_warning_trend():
    with st.expander("Xu hướng cảnh báo qua các lượt quét"):
        artifact = st.file_uploader("Tải compatibility-trend.json", type=["json"], max_upload_size=MAX_ARCHIVE_MIB,
                                    key="compatibility_trend_upload")
        if artifact is None:
            return
        try:
            trend = load_trend(artifact.getvalue())
        except (ValueError, RecursionError) as exc:
            st.error(f"Không đọc được báo cáo xu hướng. {exc}")
            return
        targets, runs = trend["targets"], trend["runs"]
        key = "compatibility_trend_" + artifact.file_id
        target = st.selectbox("Python trong báo cáo", targets, index=len(targets) - 1, key=key + "_target")
        rules = sorted({rule for run in runs for rule in run["counts"][target]})
        rule = st.selectbox("Quy tắc trong báo cáo", [None, *rules], format_func=lambda value: value or "Tất cả",
                            key=key + "_rule_" + target)
        rows = [{"Lượt workflow": run["run_number"], "Cảnh báo": warning_count(run, target, rule)} for run in runs]
        if len(rows) > 1:
            st.line_chart(rows, x="Lượt workflow", y="Cảnh báo")
        st.dataframe(rows, hide_index=True)


def _plan_sources(uploaded, editor):
    if editor:
        return [(editor[0], editor[1].encode("utf-8"))]
    if len(uploaded) > MAX_SOURCE_FILES or sum(item.size for item in uploaded) > MAX_TOTAL_SOURCE_BYTES:
        st.info("Chọn tối đa 200 tệp Python với tổng dung lượng 20 MiB.")
        return []
    if len(uploaded) > 1 and any(item.name.lower().endswith(".zip") for item in uploaded):
        st.info("Chọn một ZIP riêng hoặc một nhóm tệp Python để đối chiếu kế hoạch.")
        return []
    if len({item.name.casefold() for item in uploaded}) != len(uploaded):
        st.info("Tên tệp Python bị trùng. Dùng một ZIP để giữ đường dẫn thư mục.")
        return []
    return [(item.name, item.getvalue()) for item in uploaded]


def _select_imported_fixes(matches, plan_id):
    filters = ("Tất cả", "Có thể chọn", "Cần xem lại")
    scope = st.selectbox("Lọc kế hoạch", filters, key="compatibility_imported_plan_filter")
    labels = {"ready": "Sẵn sàng xuất", "manual": "Sửa thủ công", "skipped": "Bỏ qua"}
    rows, options = [], {}
    for entry, match, detail in matches:
        if (scope == "Có thể chọn" and match is None) or (scope == "Cần xem lại" and match is not None):
            continue
        path, line, column, rule = entry["path"], entry["line"], entry["column"], entry["rule_id"]
        rows.append({"Tệp": path, "Dòng": line, "Cột": column, "Quy tắc": rule, "Kế hoạch": labels[entry["status"]],
                     "Đối chiếu nguồn": detail, "Lý do": entry["reason"]})
        if match is not None:
            options[f"{path}:{line}:{column} · {rule}"] = match
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.info("Không có cảnh báo nào trong bộ lọc này.")
    selected = {}
    if options:
        key = "compatibility_imported_fixes_" + digest([plan_id, list(options)])
        for option in st.multiselect("Chọn bản sửa từ kế hoạch", list(options), key=key):
            path, position = options[option]
            selected.setdefault(path, set()).add(position)
    return selected


def _show_imported_patch_plan(*, uploaded=(), editor=None):
    with st.expander("Nạp kế hoạch bản vá JSON"):
        plan = st.file_uploader("Tải JSON từ --patch-plan", type=["json"], max_upload_size=MAX_ARCHIVE_MIB,
                                key="compatibility_patch_plan_upload")
        if plan is None:
            return
        try:
            entries = load_patch_plan(plan.getvalue())
        except (ValueError, RecursionError) as exc:
            st.error(f"Không đọc được kế hoạch bản vá. {exc}")
            return
        sources = _plan_sources(uploaded, editor)
        archives = {}
        report = scan_uploads(sources, "3.12", archive_members=archives)
        archive_name, members = next(iter(archives.items()), (None, dict(sources)))
        files = {row["path"]: row["findings"] for row in report["files"]}
        matches = match_patch_plan(entries, members, files, archive_name=archive_name)
        selected = _select_imported_fixes(matches, plan.file_id)
        _show_manual_downloads(entries, "imported_patch_plan")
    if selected:
        name = archive_name or "compatibility-plan"
        _show_patch_bundle(name, members, files, report["errors"], sources, archive_name=archive_name,
                           selected=selected, key_prefix="imported_patch_bundle_")


def _patchable_files(files):
    return {path: [finding for finding in findings if finding["rule_id"] in PATCH_RULES]
            for path, findings in files.items() if any(finding["rule_id"] in PATCH_RULES for finding in findings)}


def _show_archive_patches(archives, uploads, files, errors, target):
    if target != "3.12":
        return
    candidates = [name for name, members in archives.items()
                  if any(finding["rule_id"] in PATCH_RULES for path in members
                         for finding in files.get(f"{name}!/{path}", ()))]
    if not candidates or not st.checkbox("Xem trước bản vá gộp cho ZIP", key="patch_archive_preview"):
        return
    name = (st.selectbox("ZIP cần xem bản vá", candidates, key="patch_archive_selection")
            if len(candidates) > 1 else candidates[0])
    _show_patch_bundle(name, archives[name], files, errors, [(name, uploads[name])], archive_name=name)


def _show_editor_patch(filename, source, files, target):
    if (target == "3.12" and _patchable_files(files)
            and st.checkbox("Tạo bản vá theo cảnh báo", key="compatibility_editor_patch_selection")):
        content = source.encode("utf-8")
        _show_patch_bundle(filename, {filename: content}, files, [], [(filename, content)])


def _show_loose_file_patch(uploaded, files, errors, target):
    if (target == "3.12" and all(item.name.lower().endswith(".py") for item in uploaded)
            and _patchable_files(files)
            and st.checkbox("Xem trước bản vá cho các tệp Python", key="compatibility_loose_patch_selection")):
        if len(uploaded) > MAX_SOURCE_FILES or sum(item.size for item in uploaded) > MAX_TOTAL_SOURCE_BYTES:
            st.info("Chọn tối đa 200 tệp Python với tổng dung lượng 20 MiB để gộp bản vá.")
            return
        sources = [(item.name, item.getvalue()) for item in uploaded]
        if len({name.casefold() for name, _ in sources}) != len(sources):
            st.warning("Tên tệp Python bị trùng. Dùng một ZIP để giữ đường dẫn thư mục.")
            return
        _show_patch_bundle("compatibility", dict(sources), files, errors, sources)


def _patch_selection(positions_by_file, key):
    scope = st.radio("Phạm vi bản vá", ("Tất cả", "Theo tệp", "Theo cảnh báo"), horizontal=True, key=key + "_scope")
    if scope == "Tất cả":
        return positions_by_file
    options = {}
    for path, positions in positions_by_file.items():
        if scope == "Theo tệp":
            options[path] = path, positions
        else:
            for rule, line, column in sorted(positions, key=lambda position: (position[1], position[2], position[0])):
                options[f"{path}:{line}:{column} · {rule}"] = path, {(rule, line, column)}
    label = "Chọn tệp cần sửa" if scope == "Theo tệp" else "Chọn cảnh báo cần sửa"
    selected = {}
    for option in st.multiselect(label, list(options), key=f"{key}_{scope}"):
        path, positions = options[option]
        selected.setdefault(path, set()).update(positions)
    return selected


def _show_manual_downloads(findings, key):
    if any(row["status"] == "manual" for row in findings):
        markdown, spreadsheet = st.columns(2)
        markdown.download_button("Tải danh sách sửa thủ công (.md)", render_manual_report(findings, format="md"),
                                 file_name="compatibility-manual.md", mime="text/markdown", key=key + "_manual_md")
        spreadsheet.download_button("Tải danh sách sửa thủ công (.csv)",
                                     render_manual_report(findings, format="csv").encode("utf-8-sig"),
                                     file_name="compatibility-manual.csv", mime="text/csv", key=key + "_manual_csv")


def _show_patch_failures(decisions, has_diff, key):
    failures = [{"Tệp": path, "Dòng": line, "Cột": column, "Quy tắc": rule, "Lý do": PATCH_REASONS[reason][1]}
                for path, positions in sorted(decisions.items())
                for (rule, line, column), reason in sorted(positions.items(), key=lambda item: item[0][1:])
                if reason != "verified"]
    if failures:
        with st.expander(f"Cảnh báo chưa có bản sửa ({len(failures)})", expanded=not has_diff):
            st.dataframe(failures, hide_index=True)
            entries = [{"path": path, "line": line, "column": column, "rule_id": rule,
                        "status": PATCH_REASONS[reason][0], "reason": PATCH_REASONS[reason][1]}
                       for path, positions in decisions.items()
                       for (rule, line, column), reason in positions.items() if reason != "verified"]
            _show_manual_downloads(entries, key)


def _show_patch_bundle(name, members, files, errors, sources, *, archive_name=None, selected=None,
                       key_prefix="patch_bundle_"):
    paths = (f"{archive_name}!/{path}" if archive_name else path for path in sorted(members))
    candidates = _patchable_files({path: files.get(path, []) for path in paths})
    if not candidates:
        st.info(f"Chưa có cảnh báo để tạo bản vá cho {name}.")
        return
    key = key_prefix + digest([name, archive_name, list(candidates)])
    if selected is None:
        positions_by_file = {path: {(finding["rule_id"], finding["line"], finding["column"]) for finding in findings}
                             for path, findings in candidates.items()}
        selected = _patch_selection(positions_by_file, key)
    if not selected:
        return
    decisions = {path: dict.fromkeys(positions, "verificationFailed")
                 for path, positions in selected.items()}
    preview = preview_source_bundle(members, files, errors, "3.12", archive_name=archive_name, selected=selected,
                                    decisions=decisions)
    if not preview:
        st.info(f"Chưa có bản vá xác minh được cho {name}.")
        _show_patch_failures(decisions, has_diff=False, key=key)
        return
    st.caption(f"{name} · {preview.files_changed} tệp có bản vá · "
               f"Số cảnh báo Python 3.12 giảm từ {preview.before_count} xuống {preview.after_count}.")
    requested = sum(map(len, selected.values()))
    exported = sum(reason == "verified" for file in decisions.values() for reason in file.values())
    if exported < requested:
        st.warning(f"Diff xử lý được {exported}/{requested} cảnh báo đã chọn.")
        _show_patch_failures(decisions, has_diff=True, key=key)
    st.code(preview.display_diff, language="diff")
    filename = f"{name}.diff"
    inputs = digest((digest(preview.diff), [(path, digest(data)) for path, data in sources]))
    cache_key = "compatibility_generated_patch_result"
    if st.button("Kiểm tra bản vá vừa tạo", key=key + "_verify"):
        with st.spinner("Đang áp thử và quét lại cho Python 3.10–3.12…"):
            st.session_state[cache_key] = inputs, check_uploaded_patch(filename, preview.diff, sources)
    cached = st.session_state.get(cache_key)
    if cached and cached[0] == inputs:
        _show_patch_check_report(cached[1], key=key + "_report")
    label = "Tải bản vá ZIP .diff" if archive_name else "Tải bản vá đã chọn .diff"
    st.download_button(label, data=preview.diff, file_name=filename, mime="text/x-diff", key=key + "_download")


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
