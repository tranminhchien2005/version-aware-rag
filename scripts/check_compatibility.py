"""Scan Python files, directories and ZIPs locally; exit 0 clean, 1 findings, 2 errors."""
import argparse
from collections import defaultdict
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import tokenize

from src.compatibility_archives import decode_python_source, preview_archive_patch, scan_archive
from src.compatibility_exports import build_sarif, build_snapshot, compare_snapshots, load_snapshot, relative_path, target_files
from src.compatibility_native import NativeSyntax
from src.compatibility_patch import PATCH_RULES, preview_encoded_patch
from src.compatibility_report import CHANGE_LABELS, CompatibilityReport, EXCLUDED_DIRECTORIES
from src.compatibility_rules import TARGETS


def _read_source(path, revisions=None):
    if revisions is not None:
        original = path.read_bytes()
        source = decode_python_source(original)
        revisions[str(path)] = sha256(original).digest()
        return source
    with tokenize.open(path) as stream:
        return stream.read()


def scan_paths(paths, target, *, baseline=None, native_syntax=None, revisions=None, archive_members=None):
    """Scan the same inputs for one version, all versions or a version change."""
    report = CompatibilityReport(target, baseline=baseline, native_syntax=native_syntax)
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
    for path in sorted(files):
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
        snapshot = build_snapshot(report, root, args.paths)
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


def _patch_candidates(report, root):
    rows = dict(target_files(report)).get("3.12", [])
    introduced = None
    if changes := report.get("snapshot_comparison"):
        introduced = {(item["path"], _position(item)) for item in changes["introduced"]
                      if item["target_version"] == "3.12"}
    selected = defaultdict(set)
    for row in rows:
        for item in row["findings"]:
            if item["rule_id"] in PATCH_RULES:
                position = _position(item)
                if introduced is None or (relative_path(root, row["path"]), position) in introduced:
                    selected[row["path"]].add(position)
    return rows, selected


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
    if path is None:
        return
    summary = {"status": "empty", "path": str(path), "target_version": "3.12",
               "files_changed": 0, "findings_resolved": 0}
    report["patch"] = summary
    if os.path.lexists(path):
        summary["status"] = "skipped"
        report["errors"].append({"path": str(path), "message": "Tệp bản vá đã tồn tại."})
        return
    if args.against_snapshot and "snapshot_comparison" not in report:
        summary["status"] = "skipped"
        return

    diffs = []
    files_changed = resolved = 0
    rows, selected = _patch_candidates(report, root)
    if archive_members:
        name, members = next(iter(archive_members.items()))
        files = {row["path"]: row["findings"] for row in rows}
        preview = preview_archive_patch(name, members, files, report["errors"], "3.12", selected=selected)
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
                    raise ValueError("Tệp nguồn đã thay đổi sau lượt quét.")
                result = preview_encoded_patch(original, source.resolve().relative_to(root).as_posix(), "3.12",
                                               selected=positions)
            except (OSError, ValueError) as exc:
                report["errors"].append({"path": filename, "message": str(exc)})
                continue
            if result:
                preview, diff = result
                diffs.append(diff)
                files_changed += 1
                resolved += preview.before_count - preview.after_count
    if diffs:
        try:
            _write_patch(path, diffs)
        except OSError as exc:
            summary["status"] = "skipped"
            report["errors"].append({"path": str(path), "message": str(exc)})
        else:
            summary.update(status="written", files_changed=files_changed, findings_resolved=resolved)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="Tệp .py, ZIP mã nguồn hoặc thư mục quét đệ quy")
    parser.add_argument("--target", required=True, choices=(*TARGETS, "all"),
                        help="Chọn phiên bản Python hoặc all để so sánh cả ba")
    parser.add_argument("--baseline", choices=TARGETS,
                        help="So với phiên bản đang dùng. Mã thoát 1 khi có phát hiện mới ở đích.")
    parser.add_argument("--format", choices=["text", "json", "sarif"], default="text")
    parser.add_argument("--python-exe", action="append", default=[], metavar="VERSION=PATH",
                        help="Dùng interpreter cục bộ đã cài để kiểm tra cú pháp. Có thể lặp tùy chọn.")
    parser.add_argument("--save-snapshot", type=Path, help="Lưu cảnh báo kèm commit Git vào tệp JSON mới.")
    parser.add_argument("--against-snapshot", type=Path, help="Đối chiếu cảnh báo với một snapshot đã lưu.")
    parser.add_argument("--patch-out", type=Path, help="Xuất bản vá Python 3.12 đã quét lại vào tệp .diff mới.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Gốc đường dẫn tương đối cho snapshot, SARIF và bản vá mã nguồn.")
    args = parser.parse_args(argv)
    if args.baseline and args.target in (args.baseline, "all"):
        parser.error("--baseline cần một --target cụ thể và khác phiên bản.")
    if args.baseline and (args.save_snapshot or args.against_snapshot):
        parser.error("So sánh giữa các commit bằng snapshot cần một lượt quét không có --baseline.")
    root = args.root.resolve()
    inputs = {path.resolve() for path in args.paths} if args.patch_out else set()
    archive_inputs = {path for path in inputs if path.is_file() and path.suffix.lower() == ".zip"}
    if args.patch_out and archive_inputs and len(inputs) != 1:
        parser.error("--patch-out cần một ZIP riêng hoặc một nhóm tệp mã nguồn cùng gốc.")
    if args.patch_out and args.save_snapshot and args.patch_out.resolve() == args.save_snapshot.resolve():
        parser.error("--patch-out và --save-snapshot cần hai tệp riêng.")
    try:
        if args.save_snapshot or args.against_snapshot or args.format == "sarif" or (args.patch_out and not archive_inputs):
            if not root.is_dir():
                raise ValueError("--root cần là thư mục tồn tại.")
            for path in args.paths:
                relative_path(root, str(path))
        native_syntax = _parse_executables(args.python_exe)
    except ValueError as exc:
        parser.error(str(exc))
    revisions = {} if args.patch_out else None
    archived = {} if args.patch_out and archive_inputs else None
    report = scan_paths(args.paths, args.target, baseline=args.baseline, native_syntax=native_syntax,
                        revisions=revisions, archive_members=archived)
    _process_snapshots(report, args, root)
    _process_patch(report, args, root, revisions, archived)
    comparison = report.get("comparison")
    targets = report.get("targets", [report])
    if args.format == "sarif":
        try:
            sarif = build_sarif(report, root)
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
