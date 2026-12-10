"""Check source with explicitly configured Python interpreters."""
import json
from pathlib import Path
import platform
import re
import subprocess
import sys

from .compatibility import CompatibilityFinding, scan_compatibility_targets
from .compatibility_native_worker import compile_error
from .compatibility_rules import TARGETS


PROBE = Path(__file__).with_name("compatibility_native_worker.py")
HOST_VERSION = ".".join(map(str, sys.version_info[:2]))
NATIVE_RULE_ID = "PY-SYNTAX-NATIVE"
FSTRING_RULE_ID = "PY-SYNTAX-FSTRING-312"


def _worker(executable, action, *arguments, source=""):
    try:
        result = subprocess.run([str(executable), "-I", "-S", "-B", "-W", "ignore", str(PROBE), action, *arguments],
                                input=source.encode("utf-8"), capture_output=True, timeout=15, check=True)
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, UnicodeError, ValueError) as exc:
        raise ValueError(f"Không chạy được bộ phân tích Python tại {executable}. {exc}") from exc


def _native_finding(source, target, diagnostic, *, python312_accepts):
    lines = re.split(r"\r\n|\n|\r", source)
    line = min(max(diagnostic["line"] or 1, 1), len(lines))
    column = min(max(diagnostic["column"] or 1, 1), len(lines[line - 1]) + 1)
    end_line = min(max(diagnostic["end_line"] or line, line), len(lines))
    end_column = min(max(diagnostic["end_column"] or column, 1), len(lines[end_line - 1]) + 1)
    if end_line == line:
        end_column = max(column, end_column)
    is_fstring = target in ("3.10", "3.11") and python312_accepts and diagnostic["message"].startswith("f-string:")
    if is_fstring:
        return CompatibilityFinding(
            FSTRING_RULE_ID, "f-string (PEP 701)", target, "3.12", line, column, end_line, end_column,
            lines[line - 1].strip(), f"Python {target} từ chối f-string mà Python 3.12 chấp nhận. {diagnostic['message']}",
            "Dùng dấu nháy khác hoặc tách biểu thức trong f-string thành biến trước khi định dạng.",
            "https://docs.python.org/3.12/whatsnew/3.12.html#pep-701-syntactic-formalization-of-f-strings",
            category="syntax").to_dict()
    return CompatibilityFinding(
        NATIVE_RULE_ID, "Cú pháp Python", target, None, line, column, end_line, end_column,
        lines[line - 1].strip(), f"Bộ biên dịch Python {target} từ chối mã nguồn. {diagnostic['message']}",
        "Đối chiếu cú pháp tại vị trí báo lỗi với tài liệu của phiên bản đích.",
        f"https://docs.python.org/{target}/reference/", category="syntax").to_dict()


class NativeSyntax:
    """Use real parsers for configured versions and the current Python."""

    def __init__(self, executables):
        self.executables = {}
        self.versions = {HOST_VERSION: platform.python_version()}
        for expected, path in executables.items():
            executable = Path(path).resolve()
            version = _worker(executable, "version")
            if expected not in TARGETS or not isinstance(version, str) or version.rsplit(".", 1)[0] != expected:
                raise ValueError(f"{executable} báo Python {version}, cần Python {expected}.")
            self.executables[expected] = executable
            self.versions[expected] = version

    def scan(self, source, targets):
        host_error = compile_error(source)
        errors = {HOST_VERSION: host_error}
        for version, executable in self.executables.items():
            errors[version] = _worker(executable, "check", source=source)
        if host_error is None:
            rows = scan_compatibility_targets(source, targets)
            findings = {target: [item.to_dict() for item in items] for target, items in rows.items()}
        else:
            accepting = [version for version in self.executables if errors[version] is None]
            if not accepting:
                raise SyntaxError(host_error["message"], ("<source>", host_error["line"],
                                                           host_error["column"], None))
            executable = self.executables[max(accepting, key=lambda value: tuple(map(int, value.split("."))))]
            findings = _worker(executable, "scan", *targets, source=source)

        for target, rows in findings.items():
            if target not in errors:
                continue
            if errors[target] is None:
                rows[:] = [row for row in rows if row["category"] != "syntax"]
                continue
            diagnostic = errors[target]
            line = diagnostic["line"] or 1
            if not any(row["category"] == "syntax" and row["line"] <= line <= row["end_line"] for row in rows):
                rows.append(_native_finding(source, target, diagnostic,
                                            python312_accepts="3.12" in errors and errors["3.12"] is None))
                rows.sort(key=lambda row: (row["line"], row["column"], row["rule_id"]))
        return findings
