"""Static checks for a documented subset of Python version changes.

Unknown conditions are scanned on both branches. Dynamic imports, argument
unpacking and interprocedural type inference are outside the supported subset.
Source is never imported or executed; a clean result is not a compatibility guarantee.
"""
import ast
import operator
from dataclasses import asdict, dataclass

from .compatibility_rules import API_RULES, SYNTAX_RULES, TARGETS
from .compatibility_syntax import syntax_sites


_COMPARISONS = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt,
                ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne}
_API_RULES = {rule.symbol: rule for rule in API_RULES if not (rule.keyword or rule.parameters)}
_ARGUMENT_RULES = {rule.symbol: rule for rule in API_RULES if rule.keyword or rule.parameters}
_RANDOM_METHODS = {
    "random.Random": ("shuffle", "sample", "seed", "randrange"),
    "random.SystemRandom": ("shuffle", "sample", "randrange"),
}
_BUILTIN_CONSTRUCTORS = {f"builtins.{kind.__name__}": kind for kind in (set, frozenset, tuple, float)}
_CONSTRUCTOR_TYPES = {
    "pathlib.Path": "instance:pathlib.Path",
    "pathlib.PosixPath": "instance:pathlib.Path",
    "pathlib.WindowsPath": "instance:pathlib.Path",
    **{name: f"instance:{name}" for name in _RANDOM_METHODS},
    **_BUILTIN_CONSTRUCTORS,
}
_BOUND_METHODS = {
    ("instance:pathlib.Path", "glob"): "pathlib.Path.glob",
    ("instance:pathlib.Path", "walk"): "pathlib.Path.walk",
    ("instance:pathlib.Path", "is_junction"): "pathlib.Path.is_junction",
    ("instance:pathlib.Path", "rglob"): "pathlib.Path.rglob",
    **{(f"instance:{name}", method): f"random.{method}"
       for name, methods in _RANDOM_METHODS.items() for method in methods},
}
_UNBOUND_METHODS = {f"{name}.{method}": f"random.{method}"
                    for name, methods in _RANDOM_METHODS.items() for method in methods}


@dataclass(frozen=True)
class CompatibilityFinding:
    rule_id: str
    symbol: str
    target_version: str
    minimum_version: str | None
    line: int
    column: int
    end_line: int
    end_column: int
    expression: str
    message: str
    suggestion: str
    documentation_url: str
    removed_in: str | None = None
    category: str = "api"

    def to_dict(self):
        return asdict(self)


class _Bindings(ast.NodeVisitor):
    """Names bound in this scope, excluding nested function/class bodies."""

    def __init__(self):
        self.names = set()
        self.external = set()

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.names.add(node.id)

    def visit_Import(self, node):
        self.names.update(alias.asname or alias.name.split(".")[0] for alias in node.names)

    def visit_ImportFrom(self, node):
        self.names.update(alias.asname or alias.name for alias in node.names)

    def visit_FunctionDef(self, node):
        self.names.add(node.name)

    visit_AsyncFunctionDef = visit_ClassDef = visit_FunctionDef

    def visit_Lambda(self, node):
        pass

    def visit_Global(self, node):
        self.external.update(node.names)

    visit_Nonlocal = visit_Global

    def visit_ExceptHandler(self, node):
        if node.name:
            self.names.add(node.name)
        self.generic_visit(node)

    def visit_ListComp(self, node):
        # Iteration targets are local; walrus targets bind in the outer scope.
        for child in ast.walk(node):
            if isinstance(child, ast.NamedExpr):
                self.visit(child.target)

    visit_SetComp = visit_GeneratorExp = visit_DictComp = visit_ListComp


class _CompatibilityVisitor(ast.NodeVisitor):
    def __init__(self, source, target):
        self.source = source
        self.lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        self.names = {name: f"builtins.{name}" for name in ("hasattr", "ImportError", "ModuleNotFoundError")}
        self.names.update({name.rsplit(".", 1)[1]: name for name in _BUILTIN_CONSTRUCTORS})
        self.class_outer = None
        self.findings = []
        self.api_rules = {symbol: rule for symbol, rule in _API_RULES.items() if rule.applies_to(target)}
        self.argument_rules = {symbol: rule for symbol, rule in _ARGUMENT_RULES.items() if rule.applies_to(target)}
        self.target = target
        self.version_pair = tuple(map(int, target.split(".")))

    def kind(self, node):
        if isinstance(node, ast.Name):
            return self.names.get(node.id)
        if isinstance(node, (ast.Set, ast.SetComp)):
            return set
        if isinstance(node, ast.Tuple):
            return tuple
        if isinstance(node, ast.Constant) and type(node.value) is float:
            return float
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            if self.kind(node.operand) is float:
                return float
        if isinstance(node, ast.NamedExpr):
            return self.kind(node.value)
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
            index = node.slice.value
            if type(index) is int and index in (0, 1) and self.kind(node.value) == "sys.version_info":
                return ("sys.version_info.major", "sys.version_info.minor")[index]
        if isinstance(node, ast.Attribute):
            parent = self.kind(node.value)
            if isinstance(parent, str):
                if parent.startswith("instance:"):
                    return _BOUND_METHODS.get((parent, node.attr))
                return f"{parent}.{node.attr}"
        if isinstance(node, ast.Call):
            return _CONSTRUCTOR_TYPES.get(self.kind(node.func))
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            if self.kind(node.left) == "instance:pathlib.Path":
                return "instance:pathlib.Path"
        return None

    def add(self, rule, node):
        if rule:
            # AST columns are UTF-8 byte offsets; reports use 1-based characters.
            column = len(self.lines[node.lineno - 1].encode("utf-8")[:node.col_offset].decode("utf-8")) + 1
            end_column = len(self.lines[node.end_lineno - 1].encode("utf-8")[:node.end_col_offset].decode("utf-8")) + 1
            self.findings.append(CompatibilityFinding(
                rule.rule_id, rule.symbol, self.target, rule.minimum_version,
                node.lineno, column, node.end_lineno, end_column,
                ast.get_source_segment(self.source, node) or "", rule.message(self.target),
                rule.suggestion, rule.documentation_url, rule.removed_in, rule.category))

    def visit_Import(self, node):
        for alias in node.names:
            name = alias.name if alias.asname else alias.name.split(".")[0]
            self.names[alias.asname or name] = name
            self.add(self.api_rules.get(name.split(".")[0]), node)

    def visit_ImportFrom(self, node):
        if not node.level and node.module:
            self.add(self.api_rules.get(node.module.split(".")[0]), node)
        for alias in node.names:
            if alias.name == "*":
                self.names.clear()
                continue
            symbol = f"{node.module}.{alias.name}" if not node.level else None
            self.names[alias.asname or alias.name] = symbol
            # A direct import is reported once, where the import itself fails.
            self.add(self.api_rules.get(symbol), node)

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.names.pop(node.id, None)

    def bind(self, target, value):
        kind = self.kind(value)
        self.visit(target)
        if isinstance(target, ast.Name):
            self.names[target.id] = kind

    def visit_Assign(self, node):
        self.visit(node.value)
        for target in node.targets:
            self.bind(target, node.value)

    def visit_AnnAssign(self, node):
        if node.value is not None:
            self.visit_Assign(ast.Assign(targets=[node.target], value=node.value))

    def visit_NamedExpr(self, node):
        self.visit(node.value)
        self.bind(node.target, node.value)

    def visit_AugAssign(self, node):
        self.visit(node.value)
        self.visit(node.target)

    def visit_Attribute(self, node):
        if isinstance(node.ctx, ast.Load):
            self.add(self.api_rules.get(self.kind(node)), node)
        self.generic_visit(node)

    def visit_Call(self, node):
        symbol = self.kind(node.func)
        unbound = _UNBOUND_METHODS.get(symbol)
        rule = self.argument_rules.get(unbound or symbol)
        # Unbound methods take self before the public parameters.
        positional_offset = 1 if unbound else 0
        if rule and rule.rejected_types:
            self.visit_typed_call(node, rule, positional_offset)
            return
        if rule:
            has_keyword = any(k.arg == rule.keyword for k in node.keywords)
            has_position = (rule.positional_number is not None
                            and sum(not isinstance(arg, ast.Starred) for arg in node.args)
                            >= rule.positional_number + positional_offset)
            if has_keyword or has_position:
                self.add(rule, node)
        self.generic_visit(node)

    def visit_typed_call(self, node, rule, positional_offset):
        self.visit(node.func)
        matches = False
        position_known = True
        for index, argument in enumerate(node.args, -positional_offset):
            if isinstance(argument, ast.Starred):
                position_known = False
            if position_known and 0 <= index < len(rule.parameters):
                matches |= self.kind(argument) in rule.rejected_types
            self.visit(argument)
        for keyword in node.keywords:
            if keyword.arg in rule.parameters:
                matches |= self.kind(keyword.value) in rule.rejected_types
            self.visit(keyword.value)
        if matches:
            self.add(rule, node)

    def visit_ListComp(self, node):
        outer = {}
        for generator in node.generators:
            self.visit(generator.iter)
            for target in ast.walk(generator.target):
                if isinstance(target, ast.Name) and isinstance(target.ctx, ast.Store):
                    outer.setdefault(target.id, self.names.get(target.id))
            self.visit(generator.target)
            for condition in generator.ifs:
                self.visit(condition)
        if isinstance(node, ast.DictComp):
            self.visit(node.key)
            self.visit(node.value)
        else:
            self.visit(node.elt)
        for name, kind in outer.items():
            self.names[name] = kind

    visit_SetComp = visit_GeneratorExp = visit_DictComp = visit_ListComp

    def function_bindings(self):
        scope = self.class_outer if self.class_outer is not None else self.names
        # Captured values can be rebound before the function is called.
        return {name: kind for name, kind in scope.items() if not isinstance(kind, type)}

    def visit_FunctionDef(self, node):
        # Defaults and decorators execute in the defining scope.
        for expression in (*node.decorator_list, *node.args.defaults, *filter(None, node.args.kw_defaults)):
            self.visit(expression)
        self.names.pop(node.name, None)
        outer, class_outer = self.names, self.class_outer
        self.names = self.function_bindings()
        self.class_outer = None
        bindings = _Bindings()
        for statement in node.body:
            bindings.visit(statement)
        for name in bindings.names - bindings.external:
            self.names.pop(name, None)
        for argument in ast.walk(node.args):
            if isinstance(argument, ast.arg):
                self.names.pop(argument.arg, None)
        for statement in node.body:
            self.visit(statement)
        self.names, self.class_outer = outer, class_outer

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        for expression in (*node.args.defaults, *filter(None, node.args.kw_defaults)):
            self.visit(expression)
        outer, class_outer = self.names, self.class_outer
        self.names = self.function_bindings()
        self.class_outer = None
        for argument in ast.walk(node.args):
            if isinstance(argument, ast.arg):
                self.names.pop(argument.arg, None)
        self.visit(node.body)
        self.names, self.class_outer = outer, class_outer

    def visit_ClassDef(self, node):
        for expression in (*node.decorator_list, *node.bases, *(k.value for k in node.keywords)):
            self.visit(expression)
        self.names.pop(node.name, None)
        outer, class_outer = self.names, self.class_outer
        self.names = outer.copy()
        self.class_outer = class_outer if class_outer is not None else outer
        for statement in node.body:
            self.visit(statement)
        self.names, self.class_outer = outer, class_outer

    def branch(self, statements, before):
        self.names = before.copy()
        for statement in statements:
            self.visit(statement)
        return self.names

    @staticmethod
    def merge(states):
        return {name: kind for name, kind in states[0].items()
                if all(state.get(name) == kind for state in states[1:])}

    def version_comparison(self, ref, literal):
        """Return comparable (version, literal) values only when micro is irrelevant."""
        symbol = self.kind(ref)
        if symbol in ("sys.version_info.major", "sys.version_info.minor"):
            if isinstance(literal, ast.Constant) and type(literal.value) is int:
                index = 0 if symbol.endswith(".major") else 1
                return self.version_pair[index], literal.value
            return None
        if not isinstance(literal, ast.Tuple) or not 1 <= len(literal.elts) <= 2:
            return None
        if not all(isinstance(item, ast.Constant) and type(item.value) is int for item in literal.elts):
            return None
        boundary = tuple(item.value for item in literal.elts)
        if symbol == "sys.version_info":
            # The full version is longer than (major, minor). Against these short
            # literals only the presence of another field matters, never its value.
            return (*self.version_pair, 0), boundary
        if isinstance(ref, ast.Subscript) and self.kind(ref.value) == "sys.version_info":
            sl = ref.slice
            if (isinstance(sl, ast.Slice) and sl.lower is None and sl.step is None
                    and isinstance(sl.upper, ast.Constant) and type(sl.upper.value) is int
                    and sl.upper.value == 2):
                return self.version_pair, boundary
        return None

    def compare_pair(self, left, op, right):
        compare = _COMPARISONS.get(type(op))
        if compare is None:
            return None
        values = self.version_comparison(left, right)
        if values is not None:
            return compare(*values)
        values = self.version_comparison(right, left)
        if values is not None:
            version, literal = values
            return compare(literal, version)
        return None

    def comparison_paths(self, node):
        left = node.left
        self.visit(left)
        false_paths = []
        for op, right in zip(node.ops, node.comparators):
            outcome = self.compare_pair(left, op, right)
            self.visit(right)
            if outcome is not True:
                # Later operands may bind names only on paths that continue.
                false_paths.append(self.names.copy())
            if outcome is False:
                return None, self.merge(false_paths)
            left = right  # Python reuses this operand in the next comparison.
        return self.names, self.merge(false_paths) if false_paths else None

    def condition_paths(self, test):
        """Visit reachable operands and return bindings for true and false outcomes.

        None marks an unreachable outcome. Keeping bindings per outcome matters
        when an operand rebinds a name and a previous operand can skip it.
        """
        if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            yes, no = self.condition_paths(test.operand)
            return no, yes
        if isinstance(test, ast.BoolOp):
            is_and = isinstance(test.op, ast.And)
            stopped = []
            continuing = self.names
            for operand in test.values:
                self.names = continuing.copy()
                yes, no = self.condition_paths(operand)
                continuing, finished = (yes, no) if is_and else (no, yes)
                if finished is not None:
                    stopped.append(finished)
                if continuing is None:
                    break
            finished = self.merge(stopped) if stopped else None
            return (continuing, finished) if is_and else (finished, continuing)
        if isinstance(test, ast.Compare):
            return self.comparison_paths(test)
        outcome = test.value if isinstance(test, ast.Constant) and type(test.value) is bool else None
        if (isinstance(test, ast.Call) and self.kind(test.func) == "builtins.hasattr"
                and len(test.args) == 2 and not test.keywords):
            obj, attr = test.args
            if isinstance(attr, ast.Constant) and isinstance(attr.value, str):
                owner = self.kind(obj)
                symbol = _BOUND_METHODS.get((owner, attr.value), f"{owner}.{attr.value}")
                rule = _API_RULES.get(symbol)
                if rule:
                    outcome = not rule.applies_to(self.target)
        self.visit(test)
        return (self.names if outcome is not False else None,
                self.names if outcome is not True else None)

    def visit_BoolOp(self, node):
        paths = self.condition_paths(node)
        self.names = self.merge([state for state in paths if state is not None])

    visit_Compare = visit_BoolOp

    def visit_conditional(self, test, body, otherwise):
        yes, no = self.condition_paths(test)
        states = []
        if yes is not None:
            states.append(self.branch(body, yes))
        if no is not None:
            states.append(self.branch(otherwise, no))
        self.names = self.merge(states)

    def visit_If(self, node):
        self.visit_conditional(node.test, node.body, node.orelse)

    def visit_IfExp(self, node):
        self.visit_conditional(node.test, [node.body], [node.orelse])

    def visit_For(self, node):
        self.visit(node.iter)
        before = self.names.copy()
        self.visit(node.target)
        for statement in node.body:
            self.visit(statement)
        self.names = self.merge([before, self.names])
        for statement in node.orelse:
            self.visit(statement)

    visit_AsyncFor = visit_For

    def visit_While(self, node):
        self.visit(node.test)
        before = self.names.copy()
        after = self.branch(node.body, before)
        self.names = self.merge([before, after])
        for statement in node.orelse:
            self.visit(statement)

    def visit_ExceptHandler(self, node):
        if node.type:
            self.visit(node.type)
        if node.name:
            self.names.pop(node.name, None)
        for statement in node.body:
            self.visit(statement)
        if node.name:
            self.names.pop(node.name, None)

    @staticmethod
    def single_import(statements):
        """Return (symbol, binding) for a single absolute import with one name."""
        if len(statements) != 1 or not isinstance(statements[0], (ast.Import, ast.ImportFrom)):
            return None
        stmt = statements[0]
        if len(stmt.names) != 1:
            return None
        alias = stmt.names[0]
        if isinstance(stmt, ast.ImportFrom):
            if stmt.level or alias.name == "*":
                return None
            return f"{stmt.module}.{alias.name}", alias.asname or alias.name
        return alias.name, alias.asname or alias.name.split(".")[0]

    def select_import_path(self, node):
        # A replacement must bind the same name; pass, re-raise and arbitrary
        # handler code do not establish that the missing import was handled.
        if not isinstance(node, ast.Try) or len(node.handlers) != 1:
            return False
        primary = self.single_import(node.body)
        handler = node.handlers[0]
        fallback = self.single_import(handler.body)
        if not primary or not fallback or primary[1] != fallback[1]:
            return False
        symbol, binding = primary
        if handler.name == binding:
            return False  # Python deletes the exception name after the handler.
        module, separator, member = symbol.partition(".")
        rule = _API_RULES.get(symbol)
        module_missing = module in self.api_rules
        if not rule and (module_missing or (module == "tomllib" and member in ("load", "loads"))):
            rule = _API_RULES.get(module)
        if not rule:
            return False
        errors = {self.kind(handler.type)}
        if isinstance(handler.type, ast.Tuple):
            errors = {self.kind(item) for item in handler.type.elts}
        if not errors or not errors <= {"builtins.ImportError", "builtins.ModuleNotFoundError"}:
            return False
        if rule.applies_to(self.target):
            if separator and not module_missing and "builtins.ImportError" not in errors:
                return False
            self.visit(handler)
        else:
            self.visit(node.body[0])
            for statement in node.orelse:
                self.visit(statement)
        return True

    def visit_Try(self, node):
        if not self.select_import_path(node):
            self.visit_uncertain_try(node)
        for statement in node.finalbody:
            self.visit(statement)

    def visit_uncertain_try(self, node):
        before = self.names.copy()
        body = self.branch(node.body, before)
        success = self.branch(node.orelse, body)
        # An exception may occur before any rebinding in the body.
        handler_start = self.merge([before, body])
        handlers = [self.branch([handler], handler_start) for handler in node.handlers]
        self.names = self.merge([success, *handlers])

    visit_TryStar = visit_Try


def scan_compatibility(source, target):
    """Return positioned findings for supported rules, sorted in source order."""
    return scan_compatibility_targets(source, [target])[target]


def scan_compatibility_targets(source, targets):
    """Parse the file once, then resolve branches independently for each target."""
    targets = tuple(dict.fromkeys(targets))
    if not targets or any(target not in TARGETS for target in targets):
        raise ValueError("Phiên bản đích chưa được hỗ trợ.")
    tree = ast.parse(source)
    syntax = list(syntax_sites(tree, source)) if any(rule.applies_to(target)
                                                   for rule in SYNTAX_RULES for target in targets) else []
    results = {}
    for target in targets:
        visitor = _CompatibilityVisitor(source, target)
        for rule, span in syntax:
            if rule.applies_to(target):
                visitor.add(rule, span)
        visitor.visit(tree)
        unique = {(f.line, f.column, f.rule_id): f for f in visitor.findings}
        results[target] = [unique[key] for key in sorted(unique)]
    return results


def scan_rglob(source, target):
    """Backward-compatible entry point for the original Path.rglob-only check."""
    return [(f.line, f.expression) for f in scan_compatibility(source, target)
            if f.rule_id == "PY-PATH-RGLOB-CASE"]
