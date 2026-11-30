"""Static check for the case_sensitive keyword added to Path.rglob in 3.12."""
import ast


TARGETS = ("3.10", "3.11", "3.12")
RGLOB_DOC = "https://docs.python.org/3.12/library/pathlib.html#pathlib.Path.rglob"


class PathVisitor(ast.NodeVisitor):
    """Track simple imports and assignments within their lexical scopes."""

    def __init__(self):
        self.names = {}
        self.calls = []

    def kind(self, node):
        if isinstance(node, ast.Name):
            return self.names.get(node.id)
        if isinstance(node, ast.Attribute) and node.attr == "Path" and self.kind(node.value) == "pathlib":
            return "constructor"
        if isinstance(node, ast.Call) and self.kind(node.func) == "constructor":
            return "instance"
        return None

    def visit_Import(self, node):
        for alias in node.names:
            self.names[alias.asname or alias.name.split(".")[0]] = "pathlib" if alias.name == "pathlib" else None

    def visit_ImportFrom(self, node):
        for alias in node.names:
            if alias.name == "*":
                self.names.clear()
                continue
            is_path = node.level == 0 and node.module == "pathlib" and alias.name == "Path"
            self.names[alias.asname or alias.name] = "constructor" if is_path else None

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.names.pop(node.id, None)

    def visit_Assign(self, node):
        self.visit(node.value)
        kind = self.kind(node.value)
        for target in node.targets:
            self.visit(target)
            if isinstance(target, ast.Name):
                self.names[target.id] = kind

    def visit_AnnAssign(self, node):
        if node.value is not None:
            self.visit_Assign(ast.Assign(targets=[node.target], value=node.value))

    def visit_ListComp(self, node):
        # Only iteration variables are local. A walrus can rebind an outer name.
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
            if kind is None:
                self.names.pop(name, None)
            else:
                self.names[name] = kind

    visit_SetComp = visit_GeneratorExp = visit_DictComp = visit_ListComp

    def visit_FunctionDef(self, node):
        self.names.pop(node.name, None)
        outer = self.names
        self.names = outer.copy()
        for argument in ast.walk(node.args):
            if isinstance(argument, ast.arg):
                self.names.pop(argument.arg, None)
        for statement in node.body:
            self.visit(statement)
        self.names = outer

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self.names.pop(node.name, None)
        outer = self.names
        self.names = outer.copy()
        for statement in node.body:
            self.visit(statement)
        self.names = outer

    def visit_If(self, node):
        self.visit(node.test)
        before = self.names.copy()
        for statement in node.body:
            self.visit(statement)
        after_body = self.names
        self.names = before
        for statement in node.orelse:
            self.visit(statement)
        self.names = {name: kind for name, kind in after_body.items() if self.names.get(name) == kind}

    def visit_Call(self, node):
        method = node.func
        if (isinstance(method, ast.Attribute) and method.attr == "rglob"
                and self.kind(method.value) == "instance"
                and any(keyword.arg == "case_sensitive" for keyword in node.keywords)):
            self.calls.append(node)
        self.generic_visit(node)


def scan_rglob(source, target):
    """Return (line, expression) for calls using the unsupported keyword."""
    if target not in TARGETS:
        raise ValueError("Phiên bản đích chưa được hỗ trợ.")
    tree = ast.parse(source)
    if target == "3.12":
        return []
    visitor = PathVisitor()
    visitor.visit(tree)
    return [(call.lineno, ast.get_source_segment(source, call)) for call in visitor.calls]
