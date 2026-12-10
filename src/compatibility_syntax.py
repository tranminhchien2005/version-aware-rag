"""Locate selected versioned grammar features independently of control flow."""
import ast
from dataclasses import dataclass
from io import StringIO
import re
import tokenize

from .compatibility_rules import SYNTAX_RULES


_RULES = {rule.rule_id: rule for rule in SYNTAX_RULES}
_TYPE_ALIAS = getattr(ast, "TypeAlias", ())
_TRY_STAR = getattr(ast, "TryStar", ())
_EXCEPT_STAR = re.compile(r"except(?:[ \t\f]|\\(?:\r\n|\n|\r))*\*")


@dataclass(frozen=True)
class _Span:
    lineno: int
    col_offset: int
    end_lineno: int
    end_col_offset: int

    @classmethod
    def through(cls, first, last):
        return cls(first.lineno, first.col_offset, last.end_lineno, last.end_col_offset)


def _except_star_span(source, handler):
    header = _Span.through(handler, handler.type)
    segment = ast.get_source_segment(source, header)
    if segment and (match := _EXCEPT_STAR.match(segment)):
        lines = re.split(r"\r\n|\r|\n", match[0])
        end_column = len(lines[-1].encode("utf-8"))
        if len(lines) == 1:
            end_column += handler.col_offset
        return _Span(handler.lineno, handler.col_offset, handler.lineno + len(lines) - 1, end_column)
    return header


def _enclosed_tuple(source, node):
    """Tell a parenthesized tuple display from a comma list of expressions."""
    segment = ast.get_source_segment(source, node)
    if not segment or not (segment.startswith("(") and segment.endswith(")")):
        return False
    lines = re.split(r"\r\n|\r|\n", segment)
    end = len(lines), len(lines[-1])
    depth = 0
    for token in tokenize.generate_tokens(StringIO(segment, newline=None).readline):
        if token.type == tokenize.OP:
            if token.string == "(":
                depth += 1
            elif token.string == ")":
                depth -= 1
                if not depth:
                    return token.end == end
    return False


def _bare_unpack(source, node):
    if isinstance(node, ast.Tuple):
        star = next((item for item in node.elts if isinstance(item, ast.Starred)), None)
        if star is not None and not _enclosed_tuple(source, node):
            return star


def syntax_sites(tree, source):
    for node in ast.walk(tree):
        if isinstance(node, _TRY_STAR):
            for handler in node.handlers:
                yield _RULES["PY-SYNTAX-EXCEPT-STAR"], _except_star_span(source, handler)
        elif isinstance(node, ast.Subscript):
            if star := _bare_unpack(source, node.slice):
                yield _RULES["PY-SYNTAX-SUBSCRIPT-UNPACK"], star
        elif isinstance(node, ast.arguments) and node.vararg is not None:
            if isinstance(node.vararg.annotation, ast.Starred):
                yield _RULES["PY-SYNTAX-VARARG-UNPACK"], node.vararg.annotation
        elif isinstance(node, _TYPE_ALIAS):
            yield _RULES["PY-SYNTAX-TYPE-ALIAS"], _Span.through(node, node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            parameters = getattr(node, "type_params", ())
            if parameters:
                yield _RULES["PY-SYNTAX-TYPE-PARAMETERS"], _Span.through(parameters[0], parameters[-1])
