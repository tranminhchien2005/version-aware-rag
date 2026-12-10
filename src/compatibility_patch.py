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
            return statement, {alias.name for alias in statement.names}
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
    operations = set()
    for node in nodes:
        if not isinstance(node, ast.Name) or node.id != name:
            continue
        parent = parents[node]
        if not isinstance(parent, ast.Attribute) or not isinstance(parent.ctx, ast.Load):
            return None
        operations.add(parent.attr)
    return statement, operations


def imp_question_operations(source, finding):
    """Expose only public API names to the migration question, independent of local aliases."""
    try:
        binding = _imp_binding(source, finding, finding["expression"])
    except (SyntaxError, ValueError, RecursionError):
        return ()
    if binding is None:
        return ()
    return tuple(sorted(binding[1] & _IMP_QUESTION_OPERATIONS))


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


def _imp_edit(source, finding, expression):
    binding = _imp_binding(source, finding, expression)
    if binding is None:
        return None
    statement, operations = binding
    if not operations or operations.difference(_IMP_REPLACEMENTS):
        return None
    destinations = {_IMP_REPLACEMENTS[operation] for operation in operations}
    if len(destinations) != 1:
        return _split_imp_from(source, finding, expression, statement) if isinstance(statement, ast.ImportFrom) else None
    replacement = re.sub(r"\bimp\b", destinations.pop(), expression, count=1)
    if isinstance(statement, ast.Import) and not statement.names[0].asname:
        replacement += " as imp"
    return replacement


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


def preview_encoded_patch(original, path, target, *, selected=None, filename=None):
    """Verify a patch while preserving the original encoding and physical line endings."""
    member = PurePosixPath(path)
    if (member.is_absolute() or ".." in member.parts or member.as_posix() != path
            or any(char in path for char in ("\\", ":", "\t", "\n", "\r", "\0"))):
        return None
    try:
        encoding, _ = tokenize.detect_encoding(BytesIO(original).readline)
        source = original.decode(encoding)
        if source.encode(encoding) != original:
            return None
        preview = preview_file_patch(source, target, filename or path, selected=selected)
        if preview is None:
            return None
        revised = preview.updated_source.encode(encoding)
    except (SyntaxError, UnicodeError, LookupError):
        return None
    return preview, encoded_patch_diff(original, revised, path)


def _line_starts(source):
    return list(accumulate(map(len, _PYTHON_LINE_END.split(source)), initial=0))


def _plan_edit(source, finding, offsets):
    rule = finding["rule_id"]
    if rule not in PATCH_RULES:
        return None
    if not 1 <= finding["line"] <= finding["end_line"] < len(offsets):
        return None
    start = offsets[finding["line"] - 1] + finding["column"] - 1
    end = offsets[finding["end_line"] - 1] + finding["end_column"] - 1
    expression = source[start:end]
    if not expression or expression != finding["expression"]:
        return None
    replacement = (_configparser_edit(expression) if rule == CONFIG_RULE
                   else _imp_edit(source, finding, expression))
    if replacement is None or replacement == expression:
        return None
    return start, end, replacement


def _verified_preview(source, patched, filename, before, after):
    if len(after) >= len(before):
        return None
    before_counts = Counter((item.rule_id, item.expression) for item in before)
    after_counts = Counter((item.rule_id, item.expression) for item in after)
    if after_counts - before_counts:
        return None
    return PatchPreview(diff=_diff(source, patched, filename), before_count=len(before), after_count=len(after),
                        updated_source=patched)


def preview_patch(source, finding, target, filename):
    if target != "3.12":
        return None
    try:
        edit = _plan_edit(source, finding, _line_starts(source))
        if edit is None:
            return None
        start, end, replacement = edit
        patched = source[:start] + replacement + source[end:]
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


def preview_file_patch(source, target, filename, *, selected=None):
    """Combine independent edits and verify the final file with a single rescan."""
    if target != "3.12":
        return None
    try:
        before = scan_compatibility(source, target)
        offsets = _line_starts(source)
        edits = {edit for finding in before if finding.rule_id in PATCH_RULES
                 and (selected is None or (finding.rule_id, finding.line, finding.column) in selected)
                 and (edit := _plan_edit(source, finding.to_dict(), offsets))}
        if not edits:
            return None
        patched = source
        boundary = len(source)
        for start, end, replacement in sorted(edits, reverse=True):
            if end > boundary:
                return None
            patched = patched[:start] + replacement + patched[end:]
            boundary = start
        after = scan_compatibility(patched, target)
    except (SyntaxError, ValueError, RecursionError, tokenize.TokenError):
        return None
    return _verified_preview(source, patched, filename, before, after)


def preview_configparser(source, finding, target, filename):
    preview = preview_patch(source, finding, target, filename) if finding["rule_id"] == CONFIG_RULE else None
    return preview.diff if preview else None
