"""Render a compatibility summary from SARIF and workflow artifacts."""
import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote, unquote

from src.compatibility.compatibility_trend import validate_trend, warning_count


_PATCH_PROPERTY = "pythonCompatibility/patch"
_PARSER_PROPERTY = "pythonCompatibility/syntaxParser"
_FILES_SCANNED_PROPERTY = "pythonCompatibility/filesScanned"
_SUMMARY_LIMIT = 100
_STATUS_LABELS = {"manual": "Sửa thủ công", "skipped": "Bỏ qua", "notEvaluated": "Chưa đánh giá",
                  "ready": "Sẵn sàng xuất"}
_CHANGE_LABELS = {"added": "thêm", "deleted": "xóa", "renamed": "đổi tên", "modified": "sửa",
                  "copied": "sao chép", "type_changed": "đổi loại"}
_STAGE_LABELS = {"input": "Đọc đầu vào", "apply": "Áp diff", "before": "Quét trước", "after": "Quét sau"}
_CHECK_LABELS = {"passed": "Diff áp được và lượt quét sau không có cảnh báo mới.",
                 "regression": "Diff tạo cảnh báo tương thích mới.",
                 "error": "Gặp lỗi khi kiểm tra diff.",
                 "unavailable": "Chưa có báo cáo kiểm tra diff đọc được. Xem nhật ký workflow."}


def _cell(value, limit=None):
    text = " ".join(str(value).split())
    if limit and len(text) > limit:
        text = text[:limit - 1] + "…"
    return re.sub(r"([\\|`*_\[\]~])", r"\\\1", escape(text))


def _blob_url(repository_url, sha):
    if (repository_url and re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",
                                        repository_url)
            and not {".", ".."}.intersection(repository_url.split("/")[-2:])
            and isinstance(sha, str) and re.fullmatch(r"[a-fA-F0-9]{40}", sha)):
        return f"{repository_url}/blob/{sha}"
    return None


def _source_location(path, line, column, blob_url, limit):
    label = _cell(f"{line}:{column}", 200 if limit else None)
    if (not blob_url or type(line) is not int or line < 1 or ".zip!/" in path.lower()
            or any(part in ("", ".", "..") for part in path.split("/"))
            or any(char in "\\:" or ord(char) < 32 for char in path)):
        return label
    url = f"{blob_url}/{quote(path)}#L{line}"
    return label if limit and len(url) > 1800 else f"[{label}]({url})"


def _patch_check_lines(check, limit):
    status = check["status"]
    lines = ["", "### Kiểm tra bản vá", "", _CHECK_LABELS[status]]
    if status != "passed":
        lines.append("Artifact chỉ chứa các báo cáo hiện có.")
    targets = check.get("targets", [])
    if targets:
        lines.extend(["", "| Python | Trước | Sau | Mới | Đã xử lý |", "| --- | ---: | ---: | ---: | ---: |"])
        for row in targets:
            cells = (row["target_version"], row["before_count"], row["after_count"],
                     len(row["introduced"]), len(row["resolved"]))
            lines.append("| " + " | ".join(_cell(cell, 200 if limit else None) for cell in cells) + " |")
    errors = check.get("errors", [])
    if errors:
        lines.append("")
        for error in errors[:limit]:
            stage = _STAGE_LABELS.get(error["stage"], error["stage"])
            path = _cell(error["path"], 200 if limit else None)
            message = _cell(error["message"], 300 if limit else None)
            lines.append(f"- {_cell(stage, 40)} · {path} · {message}")
        if limit is not None and len(errors) > limit:
            lines.append(f"- Hiển thị {limit}/{len(errors)} lỗi. Xem chi tiết trong `compatibility-patch-check.json`.")
    return lines


def _delta_table(rows, *, by_rule=False):
    columns = "| Python | Quy tắc |" if by_rule else "| Python |"
    separator = "| --- | --- |" if by_rule else "| --- |"
    lines = [columns + " Trước | Sau | Chênh lệch | Phát sinh | Đã hết |",
             separator + " ---: | ---: | ---: | ---: | ---: |"]
    for row in rows:
        cells = [row["target_version"]]
        if by_rule:
            cells.append(row["rule_id"])
        cells.extend([row["before"], row["after"], f"{row['delta']:+d}", row["introduced"], row["resolved"]])
        lines.append("| " + " | ".join(_cell(value, 100) for value in cells) + " |")
    return lines


def _history_locations(history, repository_url, limit):
    changes = history.get("changes", {})
    sections = (("introduced", "current_git", "Cảnh báo phát sinh"),
                ("resolved", "baseline_git", "Cảnh báo đã hết"))
    if limit is not None and all(changes.get(key) for key, _, _ in sections):
        limit = max(1, limit // len(sections))
    lines = []
    for key, revision, label in sections:
        entries = changes.get(key, [])
        if not entries:
            continue
        commit = (history.get(revision) or {}).get("commit")
        blob_url = _blob_url(repository_url, commit)
        lines.extend(["", f"**{label}**", "", "| Tệp | Dòng | Python | Quy tắc |", "| --- | ---: | --- | --- |"])
        for row in entries[:limit]:
            line = _source_location(row["path"], row["line"], row["column"], blob_url, limit)
            cells = (_cell(row["path"], 200 if limit else None), line,
                     _cell(row["target_version"], 40), _cell(row["rule_id"], 100 if limit else None))
            lines.append("| " + " | ".join(cells) + " |")
        if limit is not None and len(entries) > limit:
            lines.extend(["", f"Hiển thị {limit}/{len(entries)} cảnh báo. Xem toàn bộ trong `compatibility-history.json`."])
    return lines


def _history_lines(history, repository_url, limit):
    status = history["status"]
    lines = ["", "### Biến động từ lượt quét định kỳ trước", ""]
    if status != "compared":
        labels = {"initial": "Chưa có snapshot định kỳ còn hạn để đối chiếu.",
                  "baseline_unavailable": "Chưa đọc được snapshot của lượt trước.",
                  "incompatible": "Snapshot trước dùng phạm vi, đích hoặc cấu hình bộ biên dịch khác."}
        lines.append(labels[status])
    else:
        if run := history.get("baseline_run"):
            lines.extend([f"Lượt workflow dùng làm mốc **{_cell(run, 30)}**.", ""])
        lines.extend(_delta_table(history["targets"]))
        changed_rules = [row for row in history["rules"] if row["introduced"] or row["resolved"]]
        if changed_rules:
            lines.extend(["", "**Quy tắc có biến động**", "", *_delta_table(changed_rules[:limit], by_rule=True)])
            if limit is not None and len(changed_rules) > limit:
                lines.extend(["", f"Hiển thị {limit}/{len(changed_rules)} quy tắc. "
                                  "Xem toàn bộ trong `compatibility-history.json`."])
        for change in history["compiler_changes"]:
            before, after = (_cell(change[key], 30) for key in ("before", "after"))
            lines.extend(["", f"Bộ biên dịch Python {_cell(change['target_version'], 30)} · {before} → {after}."])
        lines.extend(_history_locations(history, repository_url, limit))
    lines.extend(["", "Tải snapshot hiện tại trong artifact **python-compatibility-snapshot**."])
    return lines


def _trend_lines(trend, limit):
    trend = validate_trend(trend)
    targets = trend["targets"]
    columns = " | ".join(f"Python {target}" for target in targets)
    lines = ["", "### Xu hướng qua các lượt quét toàn repo", "", f"| Lượt workflow | {columns} |",
             "| ---: | " + " | ".join(["---:"] * len(targets)) + " |"]
    runs = trend["runs"] if limit is None else trend["runs"][-limit:]
    for run in runs:
        counts = " | ".join(str(warning_count(run, target)) for target in targets)
        lines.append(f"| {run['run_number']} | {counts} |")
    lines.extend(["", "Nạp `compatibility-trend.json` vào màn hình quét để xem biểu đồ theo phiên bản và quy tắc."])
    return lines


def render_summary(report, artifact, *, limit=None, patch_check=None, repository_url=None, head_sha=None,
                   scan_scope=None, changed_files=None, history=None, trend=None):
    blob_url = _blob_url(repository_url, head_sha)
    total = Counter()
    actions = []
    diffs = set()
    errors = set()
    parsers = {}
    files_scanned = None
    for run in report["runs"]:
        version = run["automationDetails"]["id"].split("/")[1]
        properties = run.get("properties", {})
        if parser_version := properties.get(_PARSER_PROPERTY):
            parsers[version] = parser_version
        if type(properties.get(_FILES_SCANNED_PROPERTY)) is int:
            files_scanned = properties[_FILES_SCANNED_PROPERTY]
        for invocation in run.get("invocations", []):
            errors.update(item["message"]["text"] for item in invocation.get("toolExecutionNotifications", [])
                          if item.get("level") == "error")
        for item in run["results"]:
            state = item.get("baselineState")
            if state == "unchanged":
                total["unchanged"] += 1
                continue
            total["new" if state == "new" else "unknown"] += 1
            patch = item.get("properties", {}).get(_PATCH_PROPERTY, {})
            status = patch.get("status", "notEvaluated")
            total[status] += 1
            if status == "exported":
                if patch.get("artifact"):
                    diffs.add(patch["artifact"])
            location = item["locations"][0]["physicalLocation"]
            path = unquote(location["artifactLocation"]["uri"])
            region = location["region"]
            actions.append((state != "new", path, region["startLine"], region.get("startColumn", 1),
                            version, item["ruleId"], status,
                            patch.get("reason", "Báo cáo chưa ghi trạng thái bản vá.")))

    check_lines = []
    if patch_check and (total["exported"] or patch_check["status"] != "unavailable"):
        try:
            check_lines = _patch_check_lines(patch_check, limit)
        except (KeyError, TypeError, AttributeError):
            patch_check = {"status": "unavailable"}
            check_lines = _patch_check_lines(patch_check, limit)

    verified = patch_check is None or patch_check["status"] == "passed"
    patch_label = "Có bản vá" if verified else "Có diff ứng viên"
    lines = ["## Kiểm tra tương thích Python", "",
             f"- Cảnh báo mới **{total['new']}** · Đã có trong snapshot **{total['unchanged']}**",
             f"- {patch_label} **{total['exported']}** · Cần sửa thủ công **{total['manual']}** · "
             f"Cần xem thêm **{sum(total[key] for key in ('skipped', 'notEvaluated'))}**"]
    if total["unknown"]:
        lines.append(f"- Chưa xác định mới hay cũ **{total['unknown']}**")
    if total["ready"]:
        lines.append(f"- Sẵn sàng xuất diff **{total['ready']}**")
    if scan_scope:
        count = f" · Đã quét **{files_scanned}** tệp" if files_scanned is not None else ""
        lines.insert(2, f"- Phạm vi · {_cell(scan_scope, 120)}{count}")
    if errors:
        lines.append(f"- Lỗi quét **{len(errors)}** · Xem thông báo chi tiết trong SARIF")
    if parsers:
        lines.append("- Bộ biên dịch đã dùng · " + ", ".join(_cell(parsers[key], 30) for key in sorted(parsers)))
    files = ["compatibility.sarif"]
    if isinstance(changed_files, dict) and isinstance(changed_files.get("files"), list):
        files.append("compatibility-changes.json")
        statuses = Counter(item.get("status") for item in changed_files["files"] if isinstance(item, dict))
        counts = [f"**{statuses[key]}** {label}" for key, label in _CHANGE_LABELS.items() if statuses[key]]
        if counts:
            lines.append("- Thay đổi tệp Python · " + " · ".join(counts))
    if history:
        files.append("compatibility-history.json")
    if trend:
        files.append("compatibility-trend.json")
    if verified:
        files.extend(sorted(diffs))
    if patch_check and patch_check["status"] != "unavailable":
        files.append("compatibility-patch-check.json")
    lines.extend(["", f"Tải **{_cell(artifact, 120 if limit else None)}** trong mục Artifacts để xem "
                  + ", ".join(_cell(name, 120 if limit else None) for name in files) + "."])
    lines.extend(check_lines)
    if history:
        try:
            lines.extend(_history_lines(history, repository_url, limit))
        except (KeyError, TypeError, ValueError, AttributeError):
            lines.extend(["", "Chưa đọc được kết quả đối chiếu snapshot."])
    if trend:
        try:
            lines.extend(_trend_lines(trend, limit))
        except ValueError:
            lines.extend(["", "Chưa đọc được chuỗi lượt quét trong báo cáo xu hướng."])
    if actions:
        lines.extend(["", "### Cảnh báo cần xem", "",
                      "| Tệp | Dòng | Python | Quy tắc | Trạng thái | Lý do |",
                      "| --- | ---: | --- | --- | --- | --- |"])
        for _, path, line, column, version, rule, status, reason in sorted(
                actions, key=lambda row: (row[0], row[6] == "exported", row[1:]))[:limit]:
            label = patch_label if status == "exported" else _STATUS_LABELS.get(status, status)
            location = _source_location(path, line, column, blob_url, limit)
            cells = [_cell(value, 200 if limit else None) for value in (path, version, rule, label, reason)]
            cells.insert(1, location)
            lines.append("| " + " | ".join(cells) + " |")
        if limit is not None and len(actions) > limit:
            lines.extend(["", f"Hiển thị {limit}/{len(actions)} cảnh báo. Xem danh sách đầy đủ trong "
                          "`compatibility-summary.md` của artifact."])
    return "\n".join(lines) + "\n"


def _load_json_report(path):
    if path is None:
        return None
    try:
        report = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(report, dict):
            return report
    except (OSError, UnicodeError, ValueError):
        pass
    return None


def _load_patch_check(path):
    if path is None:
        return None
    check = _load_json_report(path)
    if check and check.get("status") in ("passed", "regression", "error"):
        return check
    return {"status": "unavailable"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sarif", type=Path)
    parser.add_argument("--artifact", default="python-compatibility")
    parser.add_argument("--details", type=Path)
    parser.add_argument("--patch-check", type=Path)
    parser.add_argument("--repository-url")
    parser.add_argument("--head-sha")
    parser.add_argument("--scan-scope")
    parser.add_argument("--changed-files", type=Path)
    parser.add_argument("--history", type=Path)
    parser.add_argument("--trend", type=Path)
    args = parser.parse_args()
    patch_check = _load_patch_check(args.patch_check)
    changed_files = _load_json_report(args.changed_files)
    options = {"patch_check": patch_check, "repository_url": args.repository_url, "head_sha": args.head_sha,
               "scan_scope": args.scan_scope, "changed_files": changed_files, "history": _load_json_report(args.history),
               "trend": _load_json_report(args.trend)}
    try:
        report = json.loads(args.sarif.read_text(encoding="utf-8-sig"))
        summary = render_summary(report, args.artifact, limit=_SUMMARY_LIMIT, **options)
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        summary = "## Kiểm tra tương thích Python\n\nChưa có báo cáo SARIF đọc được. Xem nhật ký bước quét.\n"
        if changed_files is not None:
            summary += "\nXem danh sách thay đổi trong `compatibility-changes.json` của artifact.\n"
        print(summary, end="")
        if args.details:
            args.details.write_text(summary, encoding="utf-8")
        return
    print(summary, end="")
    if args.details:
        args.details.write_text(render_summary(report, args.artifact, **options), encoding="utf-8")


if __name__ == "__main__":
    main()
