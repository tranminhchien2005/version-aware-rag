"""Preview documented compatibility edits without executing the source."""
import ast
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from difflib import diff_bytes, unified_diff
from io import BytesIO, StringIO
from itertools import accumulate
from pathlib import PurePosixPath
import re
import symtable
import tokenize

from .compatibility import scan_compatibility


CONFIG_RULE = "PY-CONFIGPARSER-SAFE"
IMP_RULE = "PY-IMP-REMOVED"
PATCH_RULES = {CONFIG_RULE, IMP_RULE}
PATCH_REASONS = {
    "verified": ("exported", "Bản sửa đã qua quét lại và có trong tệp diff."),
    "ready": ("ready", "Bản sửa đã qua quét lại và sẵn sàng để xuất diff."),
    "unsupportedTarget": ("manual", "Phiên bản đích hiện chưa có bản vá tự động."),
    "noAutomaticRule": ("manual", "Quy tắc này hiện chỉ có hướng dẫn sửa thủ công."),
    "unsupportedSourcePattern": ("manual", "Cách viết này nằm ngoài các mẫu sửa tự động."),
    "ambiguousImportBinding": ("manual", "Chưa xác định được một import và các cách dùng bí danh an toàn."),
    "noObservedImpUsage": ("manual", "Chưa tìm thấy cách dùng imp để chọn mô-đun thay thế."),
    "manualImpMigration": ("manual", "Import dùng API imp cần chọn cách chuyển đổi thủ công theo cách gọi."),
    "debugFStringLabelChanged": ("manual", "Bản vá đổi phần chữ hiển thị do cú pháp f-string dạng biểu thức kèm dấu =."),
    "verificationFailed": ("manual", "Bước quét lại chưa xác nhận được một bản sửa an toàn."),
    "overlappingEdits": ("manual", "Các sửa đổi được chọn chồng lấn trong cùng tệp."),
    "existingFinding": ("skipped", "Cảnh báo đã có trong snapshot gốc."),
    "filteredOut": ("skipped", "Cảnh báo nằm ngoài bộ lọc tệp hoặc quy tắc của diff."),
    "archiveMemberConflict": ("skipped", "Đường dẫn thành viên ZIP trùng hoặc có lỗi quét."),
    "unsupportedPath": ("skipped", "Đường dẫn tệp không thể dùng an toàn trong diff."),
    "unsupportedEncoding": ("skipped", "Không giữ được mã hóa nguồn khi tạo diff."),
    "sourceChanged": ("skipped", "Tệp nguồn đã thay đổi sau lượt quét."),
    "sourceUnavailable": ("skipped", "Không đọc lại được tệp nguồn để tạo diff."),
    "destinationExists": ("skipped", "Tệp diff đầu ra đã tồn tại."),
    "snapshotUnavailable": ("skipped", "Chưa đối chiếu được với snapshot gốc."),
    "exportFailed": ("skipped", "Không ghi được tệp diff đầu ra."),
    "patchExportNotRequested": ("notEvaluated", "Lượt quét chưa yêu cầu xuất diff bằng --patch-out."),
}
_IMP_REPLACEMENTS = {
    "reload": "importlib",
    "cache_from_source": "importlib.util",
    "source_from_cache": "importlib.util",
}
_IMP_QUESTION_OPERATIONS = frozenset(_IMP_REPLACEMENTS) | {
    "find_module", "load_module", "load_source", "get_magic", "get_suffixes", "get_tag", "new_module", "NullImporter",
}
_PYTHON_LINE_END = re.compile(r"(?<=\n)|(?<=\r)(?!\n)")
_DYNAMIC_NAMES = {"globals", "locals", "vars", "eval", "exec", "__import__"}


@dataclass(frozen=True)
class PatchPreview:
    diff: str
    before_count: int
    after_count: int
    updated_source: str


@dataclass(frozen=True)
class _ImpBinding:
    statement: ast.Import | ast.ImportFrom
    operations: set[str]
    references: tuple[ast.Attribute, ...] = ()
    scope: symtable.SymbolTable | None = None


def _configparser_edit(expression):
    old = "SafeConfigParser"
    if expression.endswith("." + old):
        replacement = expression[:-len(old)] + "ConfigParser"
    else:
        if not expression.startswith("from"):
            return None
        statement = ast.parse(expression).body[0]
        if not isinstance(statement, ast.ImportFrom) or statement.module != "configparser" or statement.level:
            return None
        # Preserve local bindings, comments, formatting and explicit aliases.
        parts = _PYTHON_LINE_END.split(expression)
        replacement = expression
        for alias in reversed(statement.names):
            if alias.name == old:
                prefix = parts[alias.lineno - 1].encode()[:alias.col_offset].decode()
                offset = sum(map(len, parts[:alias.lineno - 1])) + len(prefix)
                name = "ConfigParser" if alias.asname else "ConfigParser as SafeConfigParser"
                replacement = replacement[:offset] + name + replacement[offset + len(old):]
    return replacement


def _nested_binding(scope, name):
    for child in scope.get_children():
        if name in child.get_identifiers():
            symbol = child.lookup(name)
            if symbol.is_local() or symbol.is_assigned():
                return True
        if _nested_binding(child, name):
            return True
    return False


def _imp_binding(source, finding, expression):
    """Get a checked import and the observed API uses of its local name."""
    if not re.match(r"(?:from|import)\s", expression):
        return None
    statement = ast.parse(expression).body[0]
    if isinstance(statement, ast.ImportFrom):
        if statement.module == "imp" and not statement.level:
            return _ImpBinding(statement, {alias.name for alias in statement.names})
        return None
    if not isinstance(statement, ast.Import) or len(statement.names) != 1 or statement.names[0].name != "imp":
        return None

    name = statement.names[0].asname or "imp"
    tree = ast.parse(source)
    if not any(isinstance(node, ast.Import) and node.lineno == finding["line"]
               and ast.get_source_segment(source, node) == expression for node in tree.body):
        return None
    scope = symtable.symtable(source, "<compatibility preview>", "exec")
    if scope.lookup(name).is_assigned() or _nested_binding(scope, name):
        return None
    nodes = list(ast.walk(tree))
    imports = [node for node in nodes if isinstance(node, ast.alias)
               and (node.asname or node.name.split(".")[0]) == name]
    if len(imports) != 1 or any(
            (isinstance(node, ast.ImportFrom) and node.names[0].name == "*")
            or (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _DYNAMIC_NAMES)
            for node in nodes):
        return None
    parents = {child: node for node in nodes for child in ast.iter_child_nodes(node)}
    references = []
    private_name = name.startswith("__") and not name.endswith("__")
    for node in nodes:
        if not isinstance(node, ast.Name) or node.id != name:
            continue
        parent = parents[node]
        if not isinstance(parent, ast.Attribute) or not isinstance(parent.ctx, ast.Load):
            return None
        if private_name:
            ancestor = parents.get(parent)
            while ancestor is not None:
                if isinstance(ancestor, ast.ClassDef):
                    return None
                ancestor = parents.get(ancestor)
        references.append(parent)
    return _ImpBinding(statement, {node.attr for node in references}, tuple(references), scope)


def imp_question_operations(source, finding):
    """Expose only public API names to the migration question, independent of local aliases."""
    try:
        binding = _imp_binding(source, finding, finding["expression"])
    except (SyntaxError, ValueError, RecursionError):
        return ()
    if binding is None:
        return ()
    return tuple(sorted(binding.operations & _IMP_QUESTION_OPERATIONS))


def _split_imp_from(source, finding, expression, statement):
    lines = _PYTHON_LINE_END.split(expression)
    offsets = _line_starts(expression)
    prefix = _PYTHON_LINE_END.split(source)[finding["line"] - 1][:finding["column"] - 1]
    indent = re.match(r"[ \t\f]*", prefix)[0]
    newline = re.search(r"\r\n|\n|\r", expression) or re.search(r"\r\n|\n|\r", source)
    eol = newline[0] if newline else "\n"
    separator = eol + indent if prefix == indent else "; "
    tokens = list(tokenize.generate_tokens(StringIO(expression, newline=None).readline))
    parenthesized = tokens[3].string == "("
    commas = [offsets[token.start[0] - 1] + token.start[1] + 1
              for token in tokens if token.type == tokenize.OP and token.string == ","]

    def offset(line, byte_column):
        chars = lines[line - 1].encode()[:byte_column].decode()
        return offsets[line - 1] + len(chars)

    edits = []
    for previous, current in zip(statement.names, statement.names[1:]):
        destination = _IMP_REPLACEMENTS[current.name]
        if _IMP_REPLACEMENTS[previous.name] == destination:
            continue
        end = offset(previous.end_lineno, previous.end_col_offset)
        start = offset(current.lineno, current.col_offset)
        header = f"from {destination} import "
        if parenthesized:
            index = bisect_right(commas, end)
            if index == len(commas) or commas[index] > start:
                return None
            comma_end = commas[index]
            # A trailing comment stays with the previous alias. Whole comment
            # lines before the next alias stay with the next import.
            line_end = re.search(r"\r\n|\n|\r", expression[comma_end:start])
            if line_end:
                boundary = comma_end + line_end.end()
                edits.append((boundary, boundary, indent + ")" + separator + header + "(" + eol))
            else:
                edits.append((comma_end, start, ")" + separator + header + "("))
        else:
            edits.append((end, start, separator + header))

    for start, end, replacement in reversed(edits):
        expression = expression[:start] + replacement + expression[end:]
    return re.sub(r"\bimp\b", _IMP_REPLACEMENTS[statement.names[0].name], expression, count=1)


def _scope_names(scope):
    return set(scope.get_identifiers()).union(*(_scope_names(child) for child in scope.get_children()))


def _split_imp_alias(source, binding, finding, expression, offsets):
    # Keep the original module binding for reload and use a fresh name for util.
    original_alias = binding.statement.names[0].asname or "imp"
    base = (f"_compat_{original_alias}_util" if original_alias.isascii()
            else f"_compat_imp_util_{finding['line']}_{finding['column']}")
    taken = _scope_names(binding.scope)
    util_alias = base
    suffix = 2
    while util_alias in taken:
        util_alias = f"{base}_{suffix}"
        suffix += 1

    prefix = source[offsets[finding["line"] - 1]:offsets[finding["line"] - 1] + finding["column"] - 1]
    newline = re.search(r"\r\n|\n|\r", source)
    separator = (newline[0] if newline else "\n") + prefix if not prefix.strip() else "; "
    replacement = re.sub(r"\bimp\b", "importlib", expression, count=1)
    if not binding.statement.names[0].asname:
        replacement += " as imp"
    replacement += separator + f"import importlib.util as {util_alias}"

    edits = []
    for reference in binding.references:
        if _IMP_REPLACEMENTS[reference.attr] != "importlib.util":
            continue
        node = reference.value
        line_start = offsets[node.lineno - 1]
        line = source[line_start:offsets[node.lineno]].encode()
        start = line_start + len(line[:node.col_offset].decode())
        end = line_start + len(line[:node.end_col_offset].decode())
        edits.append((start, end, util_alias))
    return replacement, edits


def _imp_edit(source, finding, expression, offsets):
    binding = _imp_binding(source, finding, expression)
    if binding is None:
        return None, (), "ambiguousImportBinding"
    statement, operations = binding.statement, binding.operations
    if not operations:
        return None, (), "noObservedImpUsage"
    if operations.difference(_IMP_REPLACEMENTS):
        return None, (), "manualImpMigration"
    destinations = {_IMP_REPLACEMENTS[operation] for operation in operations}
    if len(destinations) != 1:
        if not isinstance(statement, ast.ImportFrom):
            replacement, edits = _split_imp_alias(source, binding, finding, expression, offsets)
            return replacement, edits, None
        replacement = _split_imp_from(source, finding, expression, statement)
        return replacement, (), None if replacement else "unsupportedSourcePattern"
    replacement = re.sub(r"\bimp\b", destinations.pop(), expression, count=1)
    if isinstance(statement, ast.Import) and not statement.names[0].asname:
        replacement += " as imp"
    return replacement, (), None


def _patch_lines(text):
    return re.findall(r"[^\n]*\n|[^\n]+$", text)


def _diff(source, patched, filename):
    outer, separator, member = filename.partition("!/")
    path = member if separator else outer
    path = path.replace("\\", "/").replace("\t", "_").replace("\r", "_").replace("\n", "_")
    return "".join(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n"
                   for line in unified_diff(_patch_lines(source), _patch_lines(patched), fromfile=f"a/{path}\t",
                                            tofile=f"b/{path}\t"))


def encoded_patch_diff(original, patched, path):
    """Produce UTF-8 path headers while retaining each file's original hunk bytes."""
    def lines(content):
        parts = content.split(b"\n")
        return [part + b"\n" for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])

    return b"".join(line if line.endswith(b"\n") else line + b"\n\\ No newline at end of file\n"
                    for line in diff_bytes(unified_diff, lines(original), lines(patched),
                                           f"a/{path}\t".encode(), f"b/{path}\t".encode()))


def preview_encoded_patch(original, path, target, *, selected=None, filename=None, decisions=None):
    """Verify a patch while preserving the original encoding and physical line endings."""
    member = PurePosixPath(path)
    if (member.is_absolute() or ".." in member.parts or member.as_posix() != path
            or any(char in path for char in ("\\", ":", "\t", "\n", "\r", "\0"))):
        if decisions is not None:
            decisions.update(dict.fromkeys(selected or decisions, "unsupportedPath"))
        return None
    try:
        encoding, _ = tokenize.detect_encoding(BytesIO(original).readline)
        source = original.decode(encoding)
        if source.encode(encoding) != original:
            raise UnicodeError("Source encoding does not round-trip")
        preview = preview_file_patch(source, target, filename or path, selected=selected, decisions=decisions)
        if preview is None:
            return None
        revised = preview.updated_source.encode(encoding)
    except (SyntaxError, UnicodeError, LookupError):
        if decisions is not None:
            decisions.update(dict.fromkeys(selected or decisions, "unsupportedEncoding"))
        return None
    return preview, encoded_patch_diff(original, revised, path)


def _line_starts(source):
    return list(accumulate(map(len, _PYTHON_LINE_END.split(source)), initial=0))


def _fstring_literals(source):
    # Python stores the original text of a debug field alongside ordinary f-string literals.
    return tuple(
        tuple(part.value for part in node.values if isinstance(part, ast.Constant))
        for node in ast.walk(ast.parse(source)) if isinstance(node, ast.JoinedStr)
    )


def _plan_edit(source, finding, offsets):
    rule = finding["rule_id"]
    if rule not in PATCH_RULES:
        return None, "unsupportedSourcePattern"
    if not 1 <= finding["line"] <= finding["end_line"] < len(offsets):
        return None, "verificationFailed"
    start = offsets[finding["line"] - 1] + finding["column"] - 1
    end = offsets[finding["end_line"] - 1] + finding["end_column"] - 1
    expression = source[start:end]
    if not expression or expression != finding["expression"]:
        return None, "verificationFailed"
    if rule == CONFIG_RULE:
        replacement, extra, reason = _configparser_edit(expression), (), "unsupportedSourcePattern"
    else:
        replacement, extra, reason = _imp_edit(source, finding, expression, offsets)
    if replacement is None or replacement == expression:
        return None, reason or "unsupportedSourcePattern"
    edits = ((start, end, replacement), *extra)
    rewrites_reference = extra or (rule == CONFIG_RULE and expression.endswith(".SafeConfigParser"))
    if rewrites_reference:
        patched = _apply_edits(source, edits)
        if patched is None:
            return None, "overlappingEdits"
        if _fstring_literals(source) != _fstring_literals(patched):
            return None, "debugFStringLabelChanged"
    return edits, None


def _apply_edits(source, edits):
    boundary = len(source)
    for start, end, replacement in sorted(set(edits), reverse=True):
        if end > boundary:
            return None
        source = source[:start] + replacement + source[end:]
        boundary = start
    return source


def _verified_preview(source, patched, filename, before, after, *, expected_removed=None):
    if len(after) >= len(before):
        return None
    before_counts = Counter((item.rule_id, item.expression) for item in before)
    after_counts = Counter((item.rule_id, item.expression) for item in after)
    allowed = before_counts - expected_removed if expected_removed is not None else before_counts
    if after_counts - allowed:
        return None
    return PatchPreview(diff=_diff(source, patched, filename), before_count=len(before), after_count=len(after),
                        updated_source=patched)


def preview_patch(source, finding, target, filename):
    if target != "3.12":
        return None
    try:
        edit, _ = _plan_edit(source, finding, _line_starts(source))
        if edit is None:
            return None
        patched = _apply_edits(source, edit)
        if patched is None:
            return None
        before = scan_compatibility(source, target)
        after = scan_compatibility(patched, target)
    except (SyntaxError, ValueError, RecursionError, tokenize.TokenError):
        return None
    selected = (finding["rule_id"], finding["line"], finding["column"], finding["expression"])
    if not any((item.rule_id, item.line, item.column, item.expression) == selected for item in before):
        return None
    if any((item.rule_id, item.line, item.column) == selected[:3] for item in after):
        return None
    return _verified_preview(source, patched, filename, before, after)


def preview_file_patch(source, target, filename, *, selected=None, decisions=None):
    """Combine independent edits and verify the final file with a single rescan."""
    if target != "3.12":
        return None
    try:
        before = scan_compatibility(source, target)
        offsets = _line_starts(source)
        edits = {}
        for finding in before:
            position = (finding.rule_id, finding.line, finding.column)
            if finding.rule_id not in PATCH_RULES or (selected is not None and position not in selected):
                continue
            edit, reason = _plan_edit(source, finding.to_dict(), offsets)
            if edit:
                edits[position] = edit
            elif decisions is not None:
                decisions[position] = reason
        if not edits:
            return None
        patched = _apply_edits(source, (edit for finding_edits in edits.values() for edit in finding_edits))
        if patched is None:
            if decisions is not None:
                decisions.update(dict.fromkeys(edits, "overlappingEdits"))
            return None
        after = scan_compatibility(patched, target)
    except (SyntaxError, ValueError, RecursionError, tokenize.TokenError):
        return None
    expected = Counter((item.rule_id, item.expression) for item in before
                       if (item.rule_id, item.line, item.column) in edits)
    preview = _verified_preview(source, patched, filename, before, after, expected_removed=expected)
    if preview is not None and decisions is not None:
        decisions.update(dict.fromkeys(edits, "verified"))
    return preview


def preview_configparser(source, finding, target, filename):
    preview = preview_patch(source, finding, target, filename) if finding["rule_id"] == CONFIG_RULE else None
    return preview.diff if preview else None
