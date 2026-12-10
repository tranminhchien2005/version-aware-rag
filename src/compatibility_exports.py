"""Portable finding snapshots and SARIF reports for the compatibility CLI."""
from collections import Counter
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
import tokenize
from urllib.parse import quote

from .compatibility_rules import RULES


SNAPSHOT_VERSION = 1
_IGNORED_TOKENS = {tokenize.INDENT, tokenize.DEDENT, tokenize.NEWLINE, tokenize.NL,
                   tokenize.ENDMARKER, tokenize.COMMENT}
_RULES = {rule.rule_id: rule for rule in RULES}


def relative_path(root, path):
    base, separator, member = path.partition("!/")
    try:
        name = Path(base).resolve().relative_to(root).as_posix()
    except ValueError as exc:
        raise ValueError(f"Đường dẫn nằm ngoài thư mục báo cáo {root}. {base}") from exc
    return name + separator + member


def _scope(root, paths):
    return sorted({relative_path(root, str(path)) for path in paths})


def _git_metadata(root):
    try:
        commit = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
                                capture_output=True, timeout=5, check=True).stdout.decode("ascii").strip()
        dirty = subprocess.run(["git", "--no-optional-locks", "-C", str(root), "status", "--porcelain"],
                               capture_output=True, timeout=5, check=True).stdout
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return {"commit": None, "working_tree_dirty": None}
    return {"commit": commit, "working_tree_dirty": bool(dirty)}


def _normalized_expression(text):
    try:
        return [(token.type, token.string) for token in tokenize.generate_tokens(StringIO(text.strip()).readline)
                if token.type not in _IGNORED_TOKENS]
    except (tokenize.TokenError, SyntaxError):
        return text.strip()


def target_files(report):
    if comparison := report.get("comparison"):
        files = [{"path": row["path"], "findings": sorted(
            row["introduced"] + row["persistent"], key=lambda item: (item["line"], item["column"], item["rule_id"]))}
                 for row in comparison["files"]]
        return [(comparison["target_version"], files)]
    return [(row["target_version"], row["files"]) for row in report.get("targets", [report])]


def _entries(files, target, root):
    occurrences = Counter()
    for row in files:
        path = relative_path(root, row["path"])
        for finding in row["findings"]:
            source_key = [path, target, finding["rule_id"], _normalized_expression(finding["expression"])]
            fingerprint = hashlib.sha256(json.dumps(source_key, ensure_ascii=False).encode("utf-8")).hexdigest()
            occurrences[fingerprint] += 1
            yield {"path": path, "target_version": target, "rule_id": finding["rule_id"],
                   "line": finding["line"], "column": finding["column"],
                   "fingerprint": f"{fingerprint}:{occurrences[fingerprint]}"}, finding


def build_snapshot(report, root, paths):
    targets = target_files(report)
    return {"schema_version": SNAPSHOT_VERSION, "git": _git_metadata(root),
            "scope": _scope(root, paths), "targets": [target for target, _ in targets],
            "parser_version": report["parser_version"],
            "syntax_parsers": report.get("syntax_parsers", {}),
            "findings": [entry for target, files in targets for entry, _ in _entries(files, target, root)]}


def load_snapshot(path):
    snapshot = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(snapshot, dict) or snapshot.get("schema_version") != SNAPSHOT_VERSION:
        raise ValueError("Phiên bản snapshot cảnh báo không được hỗ trợ.")
    entries = snapshot.get("findings")
    if not isinstance(entries, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("fingerprint"), str)
        or not re.fullmatch(r"[0-9a-f]{64}:[1-9][0-9]*", item["fingerprint"])
        or not all(isinstance(item.get(key), str) for key in ("path", "target_version", "rule_id"))
        or not all(type(item.get(key)) is int and item[key] >= 1 for key in ("line", "column"))
        for item in entries
    ):
        raise ValueError("Danh sách cảnh báo trong snapshot không hợp lệ.")
    if len({entry["fingerprint"] for entry in entries}) != len(entries):
        raise ValueError("Snapshot chứa mã cảnh báo bị trùng.")
    return snapshot


def compare_snapshots(previous, current):
    for key in ("scope", "targets", "syntax_parsers"):
        if previous.get(key) != current[key]:
            raise ValueError("Snapshot phải cùng phạm vi quét, phiên bản đích và cấu hình interpreter.")
    old = {item["fingerprint"]: item for item in previous["findings"]}
    new = {item["fingerprint"]: item for item in current["findings"]}
    return {"baseline_git": previous.get("git"), "current_git": current["git"],
            "introduced": [item for key, item in new.items() if key not in old],
            "resolved": [item for key, item in old.items() if key not in new],
            "persistent": [item for key, item in new.items() if key in old]}


def _sarif_rule(finding):
    rule_id = finding["rule_id"]
    rule = _RULES.get(rule_id)
    descriptor = {"id": rule_id, "shortDescription": {"text": finding["symbol"]}}
    if rule:
        descriptor["helpUri"] = rule.documentation_url
        descriptor["help"] = {"text": rule.suggestion}
    elif rule_id == "PY-SYNTAX-FSTRING-312":
        descriptor["helpUri"] = finding["documentation_url"]
        descriptor["help"] = {"text": finding["suggestion"]}
    return descriptor


def build_sarif(report, root):
    changes = report.get("snapshot_comparison")
    states = {item["fingerprint"]: value for status, value in (("introduced", "new"), ("persistent", "unchanged"))
              for item in (changes or {}).get(status, [])}
    runs = []
    for target, files in target_files(report):
        rules, results = {}, []
        for entry, finding in _entries(files, target, root):
            rules.setdefault(entry["rule_id"], _sarif_rule(finding))
            physical = {
                "artifactLocation": {"uri": quote(entry["path"], safe="/")},
                "region": {"startLine": entry["line"], "startColumn": entry["column"],
                           "endLine": finding["end_line"], "endColumn": finding["end_column"]},
            }
            result = {"ruleId": entry["rule_id"], "level": "warning", "message": {"text": finding["message"]},
                      "locations": [{"physicalLocation": physical}],
                      "partialFingerprints": {"pythonCompatibility/v1": entry["fingerprint"]}}
            if entry["fingerprint"] in states:
                result["baselineState"] = states[entry["fingerprint"]]
            results.append(result)
        notifications = [{"level": "error", "message": {"text": f"{error['path']} — {error['message']}"}}
                         for error in report["errors"]]
        runs.append({"tool": {"driver": {"name": "Python Compatibility Scanner", "rules": list(rules.values())}},
                     "automationDetails": {"id": f"python-compatibility/{target}/"},
                     "columnKind": "unicodeCodePoints", "results": results,
                     "invocations": [{"executionSuccessful": not bool(notifications),
                                      "toolExecutionNotifications": notifications}]})
    return {"$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0", "runs": runs}
