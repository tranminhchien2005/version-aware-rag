"""Collect compatibility results and per-file errors across target versions."""
import platform

from .compatibility import scan_compatibility_targets
from .compatibility_rules import RULES, TARGETS


EXCLUDED_DIRECTORIES = {".git", ".venv", "venv", ".cache", "__pycache__", "node_modules"}
NOTICE = ("Kiểm tra cú pháp trên toàn tệp. Khi quét API, điều kiện chưa xác định được quét ở cả hai nhánh. "
          "Mã nguồn phải được bộ phân tích của Python đang chạy đọc được.")
CHANGE_LABELS = {
    "introduced": "Phát sinh",
    "resolved": "Đã hết",
    "persistent": "Còn tồn tại",
}


def _by_location(file):
    return {(item["rule_id"], item["line"], item["column"]): item for item in file["findings"]}


def _compare_versions(baseline, target):
    files = []
    counts = dict.fromkeys(CHANGE_LABELS, 0)
    for before, after in zip(baseline["files"], target["files"], strict=True):
        # Both scans use the same parsed source. Rule and source position
        # identify a finding even when its message mentions a different version.
        old, new = _by_location(before), _by_location(after)
        changes = {
            "introduced": [item for key, item in new.items() if key not in old],
            "resolved": [item for key, item in old.items() if key not in new],
            "persistent": [item for key, item in new.items() if key in old],
        }
        files.append({"path": after["path"], **changes})
        for status, rows in changes.items():
            counts[status] += len(rows)
    return {"baseline_version": baseline["target_version"], "target_version": target["target_version"],
            "counts": counts, "files": files}


class CompatibilityReport:
    def __init__(self, target, *, baseline=None, native_syntax=None):
        if baseline is not None and (baseline not in TARGETS or target == "all" or baseline == target):
            raise ValueError("Cần chọn hai phiên bản Python khác nhau để so sánh.")
        self.target = target
        self.baseline = baseline
        self.native_syntax = native_syntax
        if baseline is not None:
            self.targets = (baseline, target)
        else:
            self.targets = TARGETS if target == "all" else (target,)
        if any(version not in TARGETS for version in self.targets):
            raise ValueError("Phiên bản đích chưa được hỗ trợ.")
        self.errors = []
        self.files = {version: [] for version in self.targets}

    def error(self, path, exc):
        error = {"path": path, "message": str(exc)}
        if isinstance(exc, SyntaxError):
            error.update(line=exc.lineno, column=exc.offset)
        self.errors.append(error)

    def add_file(self, path, read_source):
        try:
            source = read_source()
            if self.native_syntax:
                findings_by_version = self.native_syntax.scan(source, self.targets)
            else:
                findings_by_version = {version: [item.to_dict() for item in findings]
                                       for version, findings in scan_compatibility_targets(source, self.targets).items()}
        except (OSError, UnicodeError, SyntaxError, ValueError, RecursionError) as exc:
            self.error(path, exc)
        else:
            for version, findings in findings_by_version.items():
                self.files[version].append({"path": path, "findings": findings})

    def to_dict(self):
        common = {"parser_version": platform.python_version(), "rule_count": len(RULES),
                  "files_scanned": len(self.files[self.targets[0]]), "errors": self.errors, "notice": NOTICE}
        if self.native_syntax:
            common["syntax_parsers"] = self.native_syntax.versions
            common["notice"] = ("Cú pháp được biên dịch bằng interpreter đã khai báo. "
                                "Phiên bản khác dùng các quy tắc cú pháp tĩnh. Mã nguồn chỉ được phân tích.")
        versions = [{"target_version": version, "files": files,
                     "finding_count": sum(len(item["findings"]) for item in files)}
                    for version, files in self.files.items()]
        if self.baseline is not None:
            return {**common, "comparison": _compare_versions(*versions)}
        if self.target == "all":
            return {**common, "targets": versions}
        return {**common, **versions[0]}
