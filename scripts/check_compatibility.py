"""Scan Python files/directories locally; exit 0 clean, 1 findings, 2 scan errors."""
import argparse
import json
import os
import platform
from pathlib import Path
import tokenize

from src.compatibility import scan_compatibility_targets
from src.compatibility_rules import RULES, TARGETS


EXCLUDED_DIRECTORIES = {".git", ".venv", "venv", ".cache", "__pycache__", "node_modules"}


def scan_paths(paths, target):
    """Use 'all' to compare the supported targets against the same input files."""
    targets = TARGETS if target == "all" else (target,)
    if any(version not in TARGETS for version in targets):
        raise ValueError("Phiên bản đích chưa được hỗ trợ.")
    files, errors = set(), []

    def walk_error(exc):
        errors.append({"path": str(exc.filename), "message": str(exc)})

    for value in paths:
        path = Path(value).resolve()
        if path.is_file():
            if path.suffix.lower() == ".py":
                files.add(path)
            else:
                errors.append({"path": str(path), "message": "Chỉ hỗ trợ tệp .py."})
        elif path.is_dir():
            for folder, directories, names in os.walk(path, onerror=walk_error):
                directories[:] = sorted(d for d in directories if d not in EXCLUDED_DIRECTORIES
                                        and not (Path(folder) / d).is_symlink())
                for name in sorted(names):
                    candidate = Path(folder) / name
                    if candidate.suffix.lower() == ".py" and not candidate.is_symlink():
                        files.add(candidate.resolve())
        else:
            errors.append({"path": str(path), "message": "Đường dẫn không tồn tại hoặc không phải tệp/thư mục."})
    results = {version: [] for version in targets}
    for path in sorted(files):
        try:
            with tokenize.open(path) as stream:
                source = stream.read()
            by_version = scan_compatibility_targets(source, targets)
        except (OSError, UnicodeError, SyntaxError, ValueError, RecursionError) as exc:
            error = {"path": str(path), "message": str(exc)}
            if isinstance(exc, SyntaxError):
                error.update(line=exc.lineno, column=exc.offset)
            errors.append(error)
        else:
            for version, findings in by_version.items():
                results[version].append({"path": str(path), "findings": [f.to_dict() for f in findings]})
    common = {"parser_version": platform.python_version(), "rule_count": len(RULES),
              "files_scanned": len(results[targets[0]]), "errors": errors,
              "notice": "Quét tĩnh theo phiên bản đích. Điều kiện chưa xác định được quét ở cả hai nhánh."}
    reports = [{"target_version": version, "files": rows,
                "finding_count": sum(len(row["findings"]) for row in rows)}
               for version, rows in results.items()]
    if target == "all":
        return {**common, "targets": reports}
    return {**common, **reports[0]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="Tệp .py hoặc thư mục quét đệ quy")
    parser.add_argument("--target", required=True, choices=(*TARGETS, "all"),
                        help="Chọn phiên bản Python hoặc all để so sánh cả ba")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    report = scan_paths(args.paths, args.target)
    targets = report.get("targets", [report])
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for row in targets:
            print(f"Python {row['target_version']}: {report['files_scanned']} tệp, "
                  f"{row['finding_count']} phát hiện, {len(report['errors'])} lỗi quét.")
            for result in row["files"]:
                for finding in result["findings"]:
                    print(f"{result['path']}:{finding['line']}:{finding['column']} "
                          f"[{finding['rule_id']}] {finding['message']}")
                    print(f"  {finding['suggestion']}\n  {finding['documentation_url']}")
        for error in report["errors"]:
            print(f"{error['path']}: {error['message']}")
        print(report["notice"])
    if report["errors"]:
        return 2
    return int(any(row["finding_count"] for row in targets))


if __name__ == "__main__":
    raise SystemExit(main())
