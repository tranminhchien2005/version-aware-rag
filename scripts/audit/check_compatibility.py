"""Scan Python files, directories and ZIPs locally; exit 0 clean, 1 findings, 2 errors."""
import argparse
from collections import defaultdict
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import tokenize

from src.compatibility.compatibility_archives import decode_python_source, preview_archive_patch, scan_archive
from src.compatibility.compatibility_exports import (build_sarif, build_snapshot, compare_snapshots, load_snapshot,
                                       patch_finding_status, relative_path, target_files)
from src.compatibility.compatibility_manual import render_manual_report
from src.compatibility.compatibility_native import NativeSyntax
from src.compatibility.compatibility_patch import PATCH_RULES, preview_encoded_patch
from src.compatibility.compatibility_patch_check import check_patch
from src.compatibility.compatibility_report import CHANGE_LABELS, CompatibilityReport, EXCLUDED_DIRECTORIES
from src.compatibility.compatibility_rules import TARGETS


def _read_source(path, revisions=None):
    if revisions is not None:
        original = path.read_bytes()
        source = decode_python_source(original)
        revisions[str(path)] = sha256(original).digest()
        return source
    with tokenize.open(path) as stream:
        return stream.read()


def _collect_files(paths, report):
    files = set()

    def walk_error(exc):
        report.error(str(exc.filename), exc)

    for value in paths:
        path = Path(value).resolve()
        if path.is_file():
            if path.suffix.lower() in (".py", ".zip"):
                files.add(path)
            else:
                report.error(str(path), "Chỉ hỗ trợ tệp .py hoặc .zip.")
        elif path.is_dir():
            for folder, directories, names in os.walk(path, onerror=walk_error):
                directories[:] = sorted(d for d in directories if d not in EXCLUDED_DIRECTORIES
                                        and not (Path(folder) / d).is_symlink())
                for name in sorted(names):
                    candidate = Path(folder) / name
                    if candidate.suffix.lower() == ".py" and not candidate.is_symlink():
                        files.add(candidate.resolve())
        else:
            report.error(str(path), "Đường dẫn không tồn tại hoặc không phải tệp/thư mục.")
    return sorted(files)


def _relative_python_file(name):
    path = PurePosixPath(name)
    if (path.is_absolute() or path.as_posix() != name or ".." in path.parts or path.suffix.lower() != ".py"
            or (os.name == "nt" and (PureWindowsPath(name).drive or "\\" in name))):
        raise ValueError(f"Cần đường dẫn tương đối đến tệp .py. {name!r}")
    return path


def _manifest_files(manifest, root):
    """Keep the logical scope even when a path exists only on one side of a comparison."""
    data = manifest.read_bytes()
    if data and not data.endswith(b"\0"):
        raise ValueError("--paths-from cần danh sách đường dẫn UTF-8 kết thúc bằng byte NUL.")
    names = sorted(set(data[:-1].decode("utf-8").split("\0"))) if data else []
    existing = []
    for name in names:
        relative = _relative_python_file(name)
        if any(part in EXCLUDED_DIRECTORIES for part in relative.parts[:-1]):
            continue
        path = root
        for part in relative.parts:
            path /= part
            if path.is_symlink():
                break
        else:
            if path.is_file() and path.resolve().is_relative_to(root):
                existing.append(path)
    return names, existing


def scan_paths(paths, target, *, baseline=None, native_syntax=None, revisions=None, archive_members=None):
    """Scan the same inputs for one version, all versions or a version change."""
    report = CompatibilityReport(target, baseline=baseline, native_syntax=native_syntax)
    for path in _collect_files(paths, report):
        if path.suffix.lower() == ".zip":
            try:
                with path.open("rb") as stream:
                    members = archive_members.setdefault(str(path), {}) if archive_members is not None else None
                    scan_archive(report, str(path), stream, os.fstat(stream.fileno()).st_size, members=members)
            except OSError as exc:
                report.error(str(path), exc)
        else:
            report.add_file(str(path), partial(_read_source, path, revisions))
    return report.to_dict()


def _print_findings(path, findings):
    for finding in findings:
        print(f"{path}:{finding['line']}:{finding['column']} [{finding['rule_id']}] {finding['message']}")
        print(f"  {finding['suggestion']}\n  {finding['documentation_url']}")


def _print_comparison(report, comparison):
    print(f"Python {comparison['baseline_version']} → {comparison['target_version']} · "
          f"{report['files_scanned']} tệp · {len(report['errors'])} lỗi quét")
    for status, label in CHANGE_LABELS.items():
        print(f"{label} · {comparison['counts'][status]}")
        for file in comparison["files"]:
            _print_findings(file["path"], file[status])


def _parse_executables(values):
    executables = {}
    for spec in values:
        version, separator, path = spec.partition("=")
        if not separator or version not in TARGETS or not path or version in executables:
            raise ValueError("--python-exe cần dạng PHIÊN_BẢN=ĐƯỜNG_DẪN với mỗi phiên bản khai báo một lần.")
        executables[version] = path
    return NativeSyntax(executables) if executables else None


def _process_snapshots(report, args, root):
    if report["errors"] or not (args.save_snapshot or args.against_snapshot):
        return
    context_path = root
    try:
        snapshot = build_snapshot(report, root, args.paths, scope=args.scope)
        if args.against_snapshot:
            context_path = args.against_snapshot
            old = load_snapshot(args.against_snapshot)
            report["snapshot_comparison"] = compare_snapshots(old, snapshot)
        if args.save_snapshot:
            context_path = args.save_snapshot
            content = json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n"
            with args.save_snapshot.open("x", encoding="utf-8", newline="\n") as output:
                output.write(content)
    except (OSError, UnicodeError, ValueError) as exc:
        report["errors"].append({"path": str(context_path), "message": str(exc)})


def _print_snapshot_comparison(changes):
    for status, label in CHANGE_LABELS.items():
        print(f"So với snapshot · {label.lower()} · {len(changes[status])}")
        for item in changes[status]:
            print(f"{item['path']}:{item['line']}:{item['column']} [Python {item['target_version']}] {item['rule_id']}")


def _position(finding):
    return finding["rule_id"], finding["line"], finding["column"]


def _patch_path(root, filename, archive):
    return filename.removeprefix(f"{archive}!/") if archive else relative_path(root, filename)


def _patch_candidates(report, root, args, *, archive):
    rows = dict(target_files(report)).get("3.12", [])
    introduced = None
    if changes := report.get("snapshot_comparison"):
        introduced = {(item["path"], _position(item)) for item in changes["introduced"]
                      if item["target_version"] == "3.12"}
    selected = defaultdict(set)
    excluded = defaultdict(dict)
    file_filter = set(args.patch_file)
    rule_filter = set(args.patch_rule)
    for row in rows:
        filename = row["path"]
        path = _patch_path(root, filename, archive)
        for item in row["findings"]:
            if item["rule_id"] not in PATCH_RULES:
                continue
            position = _position(item)
            if introduced is not None and (relative_path(root, filename), position) not in introduced:
                excluded[filename][position] = "existingFinding"
            elif (file_filter and path not in file_filter) or (rule_filter and item["rule_id"] not in rule_filter):
                excluded[filename][position] = "filteredOut"
            else:
                selected[filename].add(position)
    return rows, selected, excluded


def _write_patch(path, parts):
    output = path.open("xb")
    try:
        with output:
            for part in parts:
                output.write(part)
    except OSError:
        path.unlink(missing_ok=True)
        raise


def _process_patch(report, args, root, revisions, archive_members):
    path = args.patch_out
    if path is None and not args.patch_plan:
        return
    summary = {"status": "empty", "target_version": "3.12", "files_changed": 0, "findings_resolved": 0}
    if args.patch_plan:
        summary["mode"] = "plan"
    else:
        summary["path"] = str(path)
    report["patch"] = summary
    if path is not None and os.path.lexists(path):
        summary["status"] = "skipped"
        summary["blocked_reason"] = "destinationExists"
        report["errors"].append({"path": str(path), "message": "Tệp bản vá đã tồn tại."})
        return
    if args.against_snapshot and "snapshot_comparison" not in report:
        summary["status"] = "skipped"
        summary["blocked_reason"] = "snapshotUnavailable"
        return

    diffs = []
    files_changed = resolved = 0
    rows, selected, excluded = _patch_candidates(report, root, args, archive=next(iter(archive_members or ()), None))
    if args.patch_file or args.patch_rule:
        summary["filters"] = {"files": args.patch_file, "rules": args.patch_rule,
                              "excluded_findings": sum(reason == "filteredOut" for reasons in excluded.values()
                                                       for reason in reasons.values())}
    decisions = {filename: dict.fromkeys(positions, "verificationFailed")
                 for filename, positions in selected.items()}
    if archive_members:
        name, members = next(iter(archive_members.items()))
        files = {row["path"]: row["findings"] for row in rows}
        preview = preview_archive_patch(name, members, files, report["errors"], "3.12", selected=selected,
                                        decisions=decisions)
        if preview:
            diffs.append(preview.diff)
            files_changed = preview.files_changed
            resolved = preview.before_count - preview.after_count
    else:
        for filename, positions in selected.items():
            source = Path(filename)
            try:
                original = source.read_bytes()
                if sha256(original).digest() != revisions.get(filename):
                    decisions[filename].update(dict.fromkeys(positions, "sourceChanged"))
                    raise ValueError("Tệp nguồn đã thay đổi sau lượt quét.")
                result = preview_encoded_patch(original, source.resolve().relative_to(root).as_posix(), "3.12",
                                               selected=positions, decisions=decisions[filename])
            except OSError as exc:
                decisions[filename].update(dict.fromkeys(positions, "sourceUnavailable"))
                report["errors"].append({"path": filename, "message": str(exc)})
                continue
            except ValueError as exc:
                report["errors"].append({"path": filename, "message": str(exc)})
                continue
            if result:
                preview, diff = result
                diffs.append(diff)
                files_changed += 1
                resolved += preview.before_count - preview.after_count
    if diffs and args.patch_plan:
        summary.update(status="ready", files_changed=files_changed, findings_resolved=resolved)
    elif diffs:
        try:
            _write_patch(path, diffs)
        except OSError as exc:
            summary["status"] = "skipped"
            summary["blocked_reason"] = "exportFailed"
            report["errors"].append({"path": str(path), "message": str(exc)})
        else:
            summary.update(status="written", files_changed=files_changed, findings_resolved=resolved)
    for filename, reasons in excluded.items():
        decisions.setdefault(filename, {}).update(reasons)
    return decisions


def _list_patch_plan(report, root, archive_members, revisions, decisions, *, target="3.12"):
    patch = report["patch"]
    archive, members = next(iter((archive_members or {}).items()), (None, {}))
    entries = []
    for row in dict(target_files(report)).get(target, []):
        filename = row["path"]
        path = _patch_path(root, filename, archive)
        revision = sha256(members[path]).digest() if archive else revisions[filename]
        for finding in row["findings"]:
            rule, line, column = _position(finding)
            entry = {"path": path, "target_version": target, "rule_id": rule, "line": line, "column": column}
            reason = (decisions or {}).get(filename, {}).get((rule, line, column))
            state = patch_finding_status(entry, None, patch, reason)
            if state["status"] == "ready":
                state["source_sha256"] = revision.hex()
            entries.append({**entry, **state, "suggestion": finding["suggestion"],
                            "documentation_url": finding["documentation_url"]})
    return entries


def _run_patch_check(args, root, native_syntax):
    discovery = CompatibilityReport("all")
    files = _collect_files(args.paths, discovery)
    if discovery.errors:
        code = 2
        report = {"patch": str(args.check_patch), "status": "error", "applies": False,
                  "files_checked": 0, "patched_files": [], "targets": [],
                  "errors": [dict(error, stage="input") for error in discovery.errors]}
    else:
        code, report = check_patch(args.check_patch, files, root, native_syntax=native_syntax)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if report["applies"]:
            print(f"Diff khớp với mã nguồn · {len(report['patched_files'])} tệp được vá trong bản sao tạm.")
        for row in report["targets"]:
            print(f"Python {row['target_version']} · {row['before_count']} → {row['after_count']} cảnh báo · "
                  f"{len(row['introduced'])} mới · {len(row['resolved'])} đã hết")
            for finding in row["introduced"]:
                print(f"  {finding['path']}:{finding['line']}:{finding['column']} [{finding['rule_id']}]")
        for error in report["errors"]:
            print(f"{error['path']} · {error['message']}")
    return code


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path, help="Tệp .py, ZIP mã nguồn hoặc thư mục quét đệ quy")
    parser.add_argument("--paths-from", type=Path, help="Danh sách tệp .py tính từ --root, phân tách bằng byte NUL.")
    parser.add_argument("--target", choices=(*TARGETS, "all"),
                        help="Chọn phiên bản Python hoặc all để so sánh cả ba")
    parser.add_argument("--baseline", choices=TARGETS,
                        help="So với phiên bản đang dùng. Mã thoát 1 khi có phát hiện mới ở đích.")
    parser.add_argument("--format", choices=["text", "json", "sarif"], default="text")
    parser.add_argument("--python-exe", action="append", default=[], metavar="VERSION=PATH",
                        help="Dùng interpreter cục bộ đã cài để kiểm tra cú pháp. Có thể lặp tùy chọn.")
    parser.add_argument("--save-snapshot", type=Path, help="Lưu cảnh báo kèm commit Git vào tệp JSON mới.")
    parser.add_argument("--against-snapshot", type=Path, help="Đối chiếu cảnh báo với một snapshot đã lưu.")
    patch_mode = parser.add_mutually_exclusive_group()
    patch_mode.add_argument("--patch-out", type=Path, help="Xuất bản vá Python 3.12 đã quét lại vào tệp .diff mới.")
    patch_mode.add_argument("--patch-plan", action="store_true", help="Xem trước quyết định xuất bản vá cho từng cảnh báo.")
    parser.add_argument("--manual-out", type=Path, help="Xuất cảnh báo sửa thủ công từ --patch-plan sang .md hoặc .csv.")
    parser.add_argument("--patch-file", action="append", default=[], metavar="PATH",
                        help="Chỉ xuất diff cho tệp tương đối với --root hoặc bên trong ZIP. Có thể lặp tùy chọn.")
    parser.add_argument("--patch-rule", action="append", default=[], choices=sorted(PATCH_RULES),
                        help="Chỉ xuất diff cho quy tắc đã chọn. Có thể lặp tùy chọn.")
    parser.add_argument("--check-patch", type=Path, help="Áp thử diff trên bản sao tạm và quét lại 3.10–3.12.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Gốc đường dẫn tương đối cho snapshot, SARIF và bản vá mã nguồn.")
    args = parser.parse_args(argv)
    build_patch = args.patch_out is not None or args.patch_plan
    if bool(args.paths) == bool(args.paths_from):
        parser.error("Cung cấp đường dẫn mã nguồn hoặc --paths-from.")
    if (args.patch_file or args.patch_rule) and not build_patch:
        parser.error("--patch-file và --patch-rule cần --patch-out hoặc --patch-plan.")
    if args.manual_out:
        if not args.patch_plan or args.manual_out.suffix.lower() not in (".md", ".csv"):
            parser.error("--manual-out cần --patch-plan và đường dẫn .md hoặc .csv.")
        if args.save_snapshot and args.manual_out.resolve() == args.save_snapshot.resolve():
            parser.error("--manual-out và --save-snapshot cần hai tệp riêng.")
    if args.check_patch and (args.target not in (None, "all") or args.format == "sarif"
                             or args.baseline or build_patch or args.save_snapshot or args.against_snapshot):
        parser.error("--check-patch dùng cả ba phiên bản, hỗ trợ text hoặc json và là một lượt kiểm tra riêng.")
    if not args.target and not args.check_patch:
        parser.error("Cần chọn --target hoặc cung cấp --check-patch.")
    if args.patch_plan and args.target not in ("3.12", "all"):
        parser.error("--patch-plan cần --target 3.12 hoặc --target all.")
    if args.baseline and args.target in (args.baseline, "all"):
        parser.error("--baseline cần một --target cụ thể và khác phiên bản.")
    if args.baseline and (args.save_snapshot or args.against_snapshot):
        parser.error("So sánh giữa các commit bằng snapshot cần một lượt quét không có --baseline.")
    root = args.root.resolve()
    args.scope = None
    try:
        if args.paths_from:
            if not root.is_dir():
                raise ValueError("--root cần là thư mục tồn tại.")
            args.scope, args.paths = _manifest_files(args.paths_from, root)
        args.patch_file = sorted({_relative_python_file(PurePosixPath(name.replace("\\", "/")).as_posix()).as_posix()
                                  for name in args.patch_file})
        args.patch_rule = sorted(set(args.patch_rule))
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))
    inputs = {path.resolve() for path in args.paths} if build_patch else set()
    archive_inputs = {path for path in inputs if path.is_file() and path.suffix.lower() == ".zip"}
    if archive_inputs and len(inputs) != 1:
        parser.error("Lập bản vá cần một ZIP riêng hoặc một nhóm tệp mã nguồn cùng gốc.")
    if args.patch_out and args.save_snapshot and args.patch_out.resolve() == args.save_snapshot.resolve():
        parser.error("--patch-out và --save-snapshot cần hai tệp riêng.")
    try:
        if args.save_snapshot or args.against_snapshot or args.format == "sarif" or (build_patch and not archive_inputs):
            if not root.is_dir():
                raise ValueError("--root cần là thư mục tồn tại.")
            for path in args.paths:
                relative_path(root, str(path))
        native_syntax = _parse_executables(args.python_exe)
    except ValueError as exc:
        parser.error(str(exc))
    if args.check_patch:
        return _run_patch_check(args, root, native_syntax)
    revisions = {} if build_patch else None
    archived = {} if archive_inputs else None
    report = scan_paths(args.paths, args.target, baseline=args.baseline, native_syntax=native_syntax,
                        revisions=revisions, archive_members=archived)
    _process_snapshots(report, args, root)
    decisions = _process_patch(report, args, root, revisions, archived)
    if args.patch_plan and (args.format != "sarif" or args.manual_out):
        entries = _list_patch_plan(report, root, archived, revisions, decisions)
        report["patch"]["findings"] = entries
        if args.manual_out:
            if args.target == "all":
                older = [_list_patch_plan(report, root, archived, revisions, decisions, target=version)
                         for version in TARGETS if version != "3.12"]
                entries = [row for findings in (*older, entries) for row in findings]
            format = args.manual_out.suffix.lower()[1:]
            encoding = "utf-8-sig" if format == "csv" else "utf-8"
            try:
                _write_patch(args.manual_out, [render_manual_report(entries, format=format).encode(encoding)])
            except OSError as exc:
                report["errors"].append({"path": str(args.manual_out), "message": str(exc)})
            else:
                report["manual_report"] = {"path": str(args.manual_out),
                                           "findings": sum(row["status"] == "manual" for row in entries)}
    comparison = report.get("comparison")
    targets = report.get("targets", [report])
    if args.format == "sarif":
        try:
            sarif = build_sarif(report, root, decisions=decisions)
        except (OSError, ValueError) as exc:
            parser.exit(2, f"Không xuất được SARIF. {exc}\n")
        print(json.dumps(sarif, ensure_ascii=False, indent=2))
    elif args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if comparison:
            _print_comparison(report, comparison)
        else:
            for row in targets:
                print(f"Python {row['target_version']}: {report['files_scanned']} tệp, "
                      f"{row['finding_count']} phát hiện, {len(report['errors'])} lỗi quét.")
                for result in row["files"]:
                    _print_findings(result["path"], result["findings"])
        if changes := report.get("snapshot_comparison"):
            _print_snapshot_comparison(changes)
        if patch := report.get("patch"):
            if patch["status"] == "written":
                print(f"Bản vá đã quét lại · {patch['files_changed']} tệp · "
                      f"{patch['findings_resolved']} cảnh báo đã hết · {patch['path']}")
            elif patch["status"] == "empty":
                print("Chưa có bản vá Python 3.12 phù hợp để xuất.")
            if args.patch_plan:
                print(f"Xem trước bản vá · {patch['files_changed']} tệp có bản sửa đã qua quét lại.")
                for item in patch["findings"]:
                    print(f"  {item['path']}:{item['line']}:{item['column']} [{item['rule_id']}] · {item['reason']}")
            if filters := patch.get("filters"):
                print(f"Ngoài bộ lọc diff · {filters['excluded_findings']} cảnh báo có quy tắc vá.")
        if manual := report.get("manual_report"):
            print(f"Báo cáo sửa thủ công · {manual['findings']} cảnh báo · {manual['path']}")
        for error in report["errors"]:
            print(f"{error['path']}: {error['message']}")
        print(report["notice"])
    if report["errors"]:
        return 2
    if changes := report.get("snapshot_comparison"):
        return int(bool(changes["introduced"]))
    if comparison:
        return int(comparison["counts"]["introduced"] > 0)
    return int(any(row["finding_count"] for row in targets))


if __name__ == "__main__":
    raise SystemExit(main())
