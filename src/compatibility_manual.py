"""Export compatibility findings that need a manual fix."""
import csv
from html import escape
from io import StringIO
import re
from urllib.parse import quote, urlsplit

from .compatibility_rules import RULES


_RULES = {rule.rule_id: rule for rule in RULES}
_HEADERS = ("Tệp", "Dòng", "Cột", "Python", "Quy tắc", "Lý do", "Gợi ý", "Tài liệu")


def _documentation_url(url):
    if isinstance(url, str) and not any(char.isspace() for char in url):
        try:
            parsed = urlsplit(url)
        except ValueError:
            return ""
        if parsed.scheme == "https" and parsed.netloc in ("docs.python.org", "peps.python.org"):
            return quote(url, safe=":/#?&=%-._~")
    return ""


def _manual_rows(findings):
    for row in findings:
        if row["status"] != "manual":
            continue
        rule = _RULES.get(row["rule_id"])
        suggestion = row.get("suggestion") or (rule.suggestion if rule else "")
        url = _documentation_url(row.get("documentation_url")) or (rule.documentation_url if rule else "")
        yield (row["path"], row["line"], row["column"], row.get("target_version", "3.12"),
               row["rule_id"], row["reason"], suggestion, url)


def _csv_cell(value):
    if isinstance(value, str) and (value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n"))):
        return "'" + value
    return value


def _markdown_cell(value):
    return re.sub(r"([\\|`*_\[\]~])", r"\\\1", escape(" ".join(str(value).split())))


def render_manual_report(findings, *, format):
    rows = list(_manual_rows(findings))
    if format == "csv":
        buffer = StringIO(newline="")
        writer = csv.writer(buffer)
        writer.writerow(_HEADERS)
        writer.writerows(tuple(map(_csv_cell, row)) for row in rows)
        return buffer.getvalue()
    if format != "md":
        raise ValueError("Báo cáo sửa thủ công hỗ trợ .md hoặc .csv.")
    title = "# Cảnh báo tương thích cần sửa thủ công\n\n"
    if not rows:
        return title + "Không có cảnh báo cần sửa thủ công trong phạm vi này.\n"
    lines = ["| " + " | ".join(_HEADERS) + " |", "| " + " | ".join(["---"] * len(_HEADERS)) + " |"]
    for *values, url in rows:
        cells = list(map(_markdown_cell, values))
        cells.append(f"[Tài liệu Python]({url})" if url else "")
        lines.append("| " + " | ".join(cells) + " |")
    return title + "\n".join(lines) + "\n"
