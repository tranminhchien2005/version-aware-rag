"""Write a Python scan manifest and a status report for the PR changes."""
import argparse
import json
from pathlib import Path, PurePosixPath
import subprocess

from src.compatibility.compatibility_report import EXCLUDED_DIRECTORIES


_STATUSES = {"A": "added", "D": "deleted", "M": "modified", "R": "renamed", "C": "copied", "T": "type_changed"}


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, timeout=60).stdout


def _is_python(path):
    return path is not None and PurePosixPath(path).suffix.lower() == ".py"


def _in_scope(path, mode):
    return (_is_python(path) and mode.startswith("100")
            and EXCLUDED_DIRECTORIES.isdisjoint(PurePosixPath(path).parts[:-1]))


def describe_changes(root, base):
    base_sha = _git(root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").decode("ascii").strip()
    head_sha = _git(root, "rev-parse", "--verify", "HEAD").decode("ascii").strip()
    raw = _git(root, "diff", "--raw", "-z", "--find-renames", "--no-ext-diff", "--diff-filter=ACDMRT",
               base_sha, head_sha, "--")
    fields = iter(raw.split(b"\0")[:-1])
    files, scope = [], set()
    for metadata in fields:
        before_mode, after_mode, _, _, code = metadata.decode("ascii").removeprefix(":").split()
        status = code[0]
        before_path = after_path = next(fields).decode("utf-8", errors="surrogateescape")
        if status == "A":
            before_path = None
        elif status == "D":
            after_path = None
        elif status in ("R", "C"):
            after_path = next(fields).decode("utf-8", errors="surrogateescape")
        if not (_is_python(before_path) or _is_python(after_path)):
            continue
        scan_before = status != "C" and _in_scope(before_path, before_mode)
        scan_after = _in_scope(after_path, after_mode)
        if scan_before:
            scope.add(before_path)
        if scan_after:
            scope.add(after_path)
        files.append({"status": _STATUSES[status], "before_path": before_path, "after_path": after_path,
                      "scan_before": scan_before, "scan_after": scan_after})
    return {"base_sha": base_sha, "head_sha": head_sha, "scope": sorted(scope), "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Commit tổ tiên chung của PR.")
    parser.add_argument("--paths", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = describe_changes(Path.cwd(), args.base)
        args.paths.write_bytes(b"".join(path.encode("utf-8") + b"\0" for path in report["scope"]))
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
                               errors="backslashreplace")
    except (OSError, UnicodeError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"Không lập được danh sách tệp của PR. {exc}\n")


if __name__ == "__main__":
    main()
