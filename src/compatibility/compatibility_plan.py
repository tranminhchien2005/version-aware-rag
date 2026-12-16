"""Read a CLI patch plan and match its selections to the current source scan."""
from collections import defaultdict
import json
from pathlib import PurePosixPath
import re

from ..core.common import digest
from .compatibility_exports import target_files
from .compatibility_patch import PATCH_RULES


def _position(row):
    return row.get("rule_id"), row.get("line"), row.get("column")


def _legacy_findings(report):
    candidates = defaultdict(list)
    try:
        files = dict(target_files(report)).get("3.12", [])
        for file in files:
            path = file["path"].replace("\\", "/")
            for finding in file["findings"]:
                if isinstance(finding.get("expression"), str):
                    candidates[_position(finding)].append((path, finding["expression"]))
    except (AttributeError, KeyError, TypeError, ValueError):
        return {}
    return candidates


def load_patch_plan(data):
    report = json.loads(data)
    patch = report.get("patch") if isinstance(report, dict) else None
    if (not isinstance(patch, dict) or patch.get("mode") != "plan" or patch.get("target_version") != "3.12"
            or not isinstance(patch.get("findings"), list)):
        raise ValueError("Cần báo cáo JSON từ --patch-plan --format json.")

    entries = []
    positions = set()
    legacy = None
    for row in patch["findings"]:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            raise ValueError("Kế hoạch chứa cảnh báo thiếu đường dẫn tệp.")
        path = PurePosixPath(row["path"])
        rule, line, column = _position(row)
        status, reason = row.get("status"), row.get("reason")
        if (path.is_absolute() or ".." in path.parts or path.as_posix() != row["path"]
                or path.suffix.lower() != ".py" or row.get("target_version") != "3.12"
                or not isinstance(rule, str) or not rule or type(line) is not int or type(column) is not int
                or line < 1 or column < 1 or status not in ("ready", "manual", "skipped")
                or not isinstance(reason, str)):
            raise ValueError("Kế hoạch có cảnh báo sai định dạng.")
        identity = row["path"], rule, line, column
        if identity in positions:
            raise ValueError("Kế hoạch chứa cảnh báo trùng tệp và vị trí.")
        positions.add(identity)
        sha = row.get("source_sha256")
        if sha is not None and (not isinstance(sha, str) or not re.fullmatch(r"[a-f0-9]{64}", sha)):
            raise ValueError("Kế hoạch có mã băm nguồn sai định dạng.")
        expression = None
        if status == "ready" and sha is None:
            if legacy is None:
                legacy = _legacy_findings(report)
            matching = {value for filename, value in legacy.get((rule, line, column), ())
                        if filename == row["path"] or filename.endswith("/" + row["path"])}
            if len(matching) == 1:
                expression = matching.pop()
        entries.append({"path": row["path"], "rule_id": rule, "line": line, "column": column, "status": status,
                        "reason": reason, "source_sha256": sha, "expression": expression,
                        **{key: row[key] for key in ("suggestion", "documentation_url") if isinstance(row.get(key), str)}})
    return entries


def match_patch_plan(entries, members, files, *, archive_name=None):
    """Match only ready findings to the original bytes or a legacy scan expression."""
    live = {path: {_position(item): item["expression"] for item in findings} for path, findings in files.items()}
    hashes = {}
    for entry in entries:
        if entry["status"] != "ready" or entry["rule_id"] not in PATCH_RULES:
            yield entry, None, "Cần xem lý do trong kế hoạch"
            continue
        path = entry["path"]
        display_path = f"{archive_name}!/{path}" if archive_name else path
        if path not in members:
            yield entry, None, "Chưa có tệp nguồn tương ứng"
            continue
        if sha := entry["source_sha256"]:
            if path not in hashes:
                hashes[path] = digest(members[path])
            if hashes[path] != sha:
                yield entry, None, "Mã nguồn đã thay đổi sau khi lập kế hoạch"
                continue
        position = _position(entry)
        expression = live.get(display_path, {}).get(position)
        if expression is None or (sha is None and expression != entry["expression"]):
            yield entry, None, "Cảnh báo trong kế hoạch chưa khớp lượt quét hiện tại"
            continue
        yield entry, (display_path, position), "Khớp mã nguồn" if sha else "Khớp biểu thức trong kế hoạch cũ"
