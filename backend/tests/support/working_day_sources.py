"""Find test code that takes a calendar day or year from the real clock.

A day taken from the real clock changes with the date, so a test that builds its data or its clock from it
can pass on one day and fail on another. This check reads the source text only, so its own result does not
change with the date. It follows values through local and module names and through the helpers of the same
file; it cannot follow a clock that another module's function reads, or a time that the product or the
database stored.

A line, or a whole function, that has to use the real day says why in a comment: ``# real clock: <reason>``.
"""

from __future__ import annotations

import ast
import io
import re
import tokenize
from dataclasses import dataclass
from pathlib import Path

INSTANT, DAY = "instant", "day"
CLOCK_NAMES = frozenset({"utc_now", "utcnow", "working_today", "_working_today", "_planning_start"})
INSTANT_CALLS = frozenset({"datetime.datetime.now", "datetime.datetime.utcnow", "time.time", "time.time_ns"})
STRUCT_CALLS = frozenset({"time.localtime", "time.gmtime"})
DAY_CALLS = frozenset({"datetime.date.today", "datetime.datetime.today"})
WORKING_TODAY = "app.services.work_metrics.working_today"
# The clock that the working day is read from: every test starts with it fixed.
WORKING_CLOCK = "app.services.work_metrics.utc_now"
DAY_ATTRIBUTES = frozenset({"year", "month", "day", "tm_year", "tm_mon", "tm_mday", "tm_yday"})
DAY_METHODS = frozenset({"date", "toordinal", "weekday", "isoweekday", "isocalendar"})
DATE_DIRECTIVES = frozenset("YymdjbBhaAUWVGuwDFx")
EXEMPTION = re.compile(r"#\s*real clock:\s*(\S.*)")
ADVICE = ("write a fixed day, or take the server's day from work_metrics.working_today() inside the test; "
          "if the real day is meant, say why in a '# real clock: <reason>' comment")


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    what: str
    reason: str | None = None

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.what}; {self.reason or ADVICE}"


def _date_only(value: object) -> bool:
    if not isinstance(value, str):
        return False
    directives = [item for item in re.findall(r"%-?(.)", value) if item != "%"]
    return bool(directives) and set(directives) <= DATE_DIRECTIVES


def _own_nodes(body: list[ast.stmt]):
    """The nodes that run in this scope: nested functions and lambdas have scopes of their own."""

    pending = list(body)
    while pending:
        node = pending.pop()
        yield node
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            pending.extend(ast.iter_child_nodes(node))


@dataclass
class Scope:
    names: dict[str, str]  # a local name to the qualified name that it imports
    kinds: dict[str, str]  # a name, or a local function, to what it takes from the real clock

    def qualified(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return self.names.get(node.id, node.id)
        if isinstance(node, ast.Attribute):
            base = self.qualified(node.value)
            return f"{base}.{node.attr}" if base else ""
        return ""

    def real_function(self, node: ast.AST) -> bool:
        """Whether ``node`` names a function that answers from the real clock."""

        name = self.qualified(node)
        if name in INSTANT_CALLS | DAY_CALLS:
            return True
        return (name.startswith("app.") and name.rsplit(".", 1)[1] in {"utc_now", "utcnow"}
                and name != WORKING_CLOCK)

    def instant_call(self, node: ast.Call, before: bool) -> bool:
        name = self.qualified(node.func)
        if name in STRUCT_CALLS:
            return not node.args
        if name == WORKING_CLOCK:
            return before
        return name not in DAY_CALLS and self.real_function(node.func)

    def kind(self, node: ast.AST | None, before: bool = False) -> str | None:
        """What an expression takes from the real clock: an instant, a day of it, or nothing."""

        if node is None:
            return None
        if isinstance(node, ast.Name):
            return self.kinds.get(node.id)
        if isinstance(node, ast.Call):
            return self._call_kind(node, before)
        if isinstance(node, ast.Attribute):
            if node.attr in DAY_ATTRIBUTES:
                return DAY if self.kind(node.value, before) else None
            return None
        if isinstance(node, ast.Lambda):
            return self.inside(node.args, []).kind(node.body, before)
        if isinstance(node, ast.Subscript):
            inner = self.kind(node.value, before)
            return DAY if inner and self._day_slice(node) else inner
        if isinstance(node, ast.BinOp):
            return self._first([node.left, node.right], before)
        if isinstance(node, ast.BoolOp):
            return self._first(node.values, before)
        if isinstance(node, ast.IfExp):
            return self._first([node.body, node.orelse], before)
        if isinstance(node, (ast.Await, ast.NamedExpr, ast.Starred, ast.FormattedValue)):
            return self.kind(node.value, before)
        if isinstance(node, ast.Dict):
            return self._first(node.values, before)
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            return self._first(node.elts, before)
        if isinstance(node, ast.JoinedStr):
            return self._first(node.values, before)
        return None

    def _first(self, nodes: list, before: bool) -> str | None:
        found = [self.kind(node, before) for node in nodes]
        return INSTANT if INSTANT in found else DAY if DAY in found else None

    def _call_kind(self, node: ast.Call, before: bool) -> str | None:
        name = self.qualified(node.func)
        if self.instant_call(node, before):
            return INSTANT
        if name in DAY_CALLS:
            return DAY
        arguments = [*node.args, *(item.value for item in node.keywords)]
        if name == WORKING_TODAY:
            return DAY if self._working_today_reads_the_real_clock(node, before) else None
        if name == "datetime.date.fromtimestamp":
            return DAY if self._first(arguments, before) else None
        if name == "datetime.datetime.fromtimestamp":
            return INSTANT if self._first(arguments, before) else None
        if name in {"app.utils.time.as_utc", "datetime.datetime.combine", "datetime.datetime.fromisoformat",
                    "datetime.date.fromisoformat", "str", "int", "float", "min", "max"}:
            return self._first(arguments, before)
        if isinstance(node.func, ast.Name):
            return self.kinds.get(node.func.id)
        if isinstance(node.func, ast.Attribute):
            owner = self.kind(node.func.value, before)
            if owner == INSTANT:
                if node.func.attr in {"astimezone", "replace", "timestamp", "isoformat"}:
                    return INSTANT
                if node.func.attr in DAY_METHODS | {"strftime"}:
                    return DAY
            if owner == DAY and node.func.attr in DAY_METHODS | {"replace", "strftime", "isoformat"}:
                return DAY
        return None

    def _working_today_reads_the_real_clock(self, node: ast.Call, before: bool) -> bool:
        instant = node.args[1] if len(node.args) > 1 else next(
            (item.value for item in node.keywords if item.arg == "now"), None)
        return self.kind(instant, before) is not None if instant is not None else before

    @staticmethod
    def _day_slice(node: ast.Subscript) -> bool:
        cut = node.slice
        return (isinstance(cut, ast.Slice) and cut.lower is None and isinstance(cut.upper, ast.Constant)
                and isinstance(cut.upper.value, int) and 0 < cut.upper.value <= 10)

    def inside(self, arguments: ast.arguments | None, body: list[ast.stmt]) -> Scope:
        """The scope of a function (or lambda) body: its own names hide the outer ones."""

        nodes = list(_own_nodes(body))
        bound = {node.id for node in nodes if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
        if arguments is not None:
            bound |= {item.arg for item in [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs,
                                            *filter(None, [arguments.vararg, arguments.kwarg])]}
        scope = Scope({key: value for key, value in self.names.items() if key not in bound},
                      {key: value for key, value in self.kinds.items() if key not in bound})
        scope.learn(nodes)
        return scope

    def learn(self, nodes: list[ast.AST]) -> None:
        for node in nodes:
            if isinstance(node, ast.Import):
                for item in node.names:
                    local = item.asname or item.name.split(".")[0]
                    self.names[local] = item.name if item.asname else local
            elif isinstance(node, ast.ImportFrom):
                for item in node.names:
                    self.names[item.asname or item.name] = f"{node.module}.{item.name}"
        changed = True
        while changed:  # until a chain of names, in any order, has settled
            changed = False
            for node in nodes:
                for name, kind in self._bindings(node):
                    if kind and self.kinds.get(name) not in {INSTANT, kind}:
                        self.kinds[name] = kind
                        changed = True

    def _bindings(self, node: ast.AST):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            inner = self.inside(node.args, node.body)
            for item in _own_nodes(node.body):
                if isinstance(item, ast.Return):
                    yield node.name, inner.kind(item.value)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if (isinstance(target, (ast.Tuple, ast.List)) and isinstance(node.value, (ast.Tuple, ast.List))
                        and len(target.elts) == len(node.value.elts)):
                    for element, value in zip(target.elts, node.value.elts):
                        if isinstance(element, ast.Name):
                            yield element.id, self.kind(value)
                    continue
                elements = target.elts if isinstance(target, (ast.Tuple, ast.List)) else [target]
                for element in elements:
                    while isinstance(element, ast.Subscript):
                        element = element.value
                    if isinstance(element, ast.Name):
                        yield element.id, self.kind(node.value)


class _Reader(ast.NodeVisitor):
    def __init__(self, tree: ast.Module) -> None:
        self.scope = Scope({}, {})
        self.scope.learn(list(_own_nodes(tree.body)))
        self.before = True  # module and class bodies run while tests are collected
        self.helpers: list[ast.AST] = []
        self.found: list[tuple[ast.AST, str, list[ast.AST]]] = []

    def report(self, node: ast.AST, what: str) -> None:
        self.found.append((node, what, list(self.helpers)))

    def _visit_function(self, node) -> None:
        outer_scope, outer_before = self.scope, self.before
        self.helpers.append(node)
        self.before = True
        for item in [*node.decorator_list, *node.args.defaults, *filter(None, node.args.kw_defaults)]:
            self.visit(item)
        self.before = node.name.startswith("pytest_") or self._wide_fixture(node)
        self.scope = outer_scope.inside(node.args, node.body)
        for item in node.body:
            self.visit(item)
        self.helpers.pop()
        self.scope, self.before = outer_scope, outer_before

    visit_FunctionDef = visit_AsyncFunctionDef = _visit_function

    def _wide_fixture(self, node) -> bool:
        for item in node.decorator_list:
            if isinstance(item, ast.Call) and self.scope.qualified(item.func).endswith("fixture"):
                for keyword in item.keywords:
                    if keyword.arg == "scope" and getattr(keyword.value, "value", None) != "function":
                        return True
        return False

    def visit_Lambda(self, node: ast.Lambda) -> None:
        outer = self.scope
        self.scope = outer.inside(node.args, [])
        self.visit(node.body)
        self.scope = outer

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if (node.attr in DAY_ATTRIBUTES and isinstance(node.ctx, ast.Load)
                and self.scope.kind(node.value, self.before) == INSTANT):
            self.report(node, f"takes the {node.attr} of the real clock")
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> None:
        if self.scope._day_slice(node) and self.scope.kind(node.value, self.before) == INSTANT:
            self.report(node, "cuts the day out of the real clock's time")
        self.generic_visit(node)

    def visit_FormattedValue(self, node: ast.FormattedValue) -> None:
        spec = node.format_spec
        text = "".join(str(getattr(item, "value", "")) for item in spec.values) if spec else ""
        if _date_only(text) and self.scope.kind(node.value, self.before) == INSTANT:
            self.report(node, "formats the day of the real clock")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        scope, before = self.scope, self.before
        name = scope.qualified(node.func)
        arguments = [*node.args, *(item.value for item in node.keywords)]
        if name in DAY_CALLS:
            self.report(node, f"{name.split('.', 1)[1]}() takes a day from the real clock")
        elif name == "datetime.date.fromtimestamp" and any(scope.kind(item, before) for item in arguments):
            self.report(node, "date.fromtimestamp() of the real clock takes a day from it")
        elif name == WORKING_TODAY and scope._working_today_reads_the_real_clock(node, before):
            self.report(node, "working_today() reads the real clock here: the instant comes from it, or the "
                              "line runs before the test's working day is set")
        elif name == "time.strftime" and node.args and _date_only(getattr(node.args[0], "value", None)):
            if len(node.args) == 1 or scope.kind(node.args[1], before):
                self.report(node, "time.strftime() takes a day from the real clock")
        elif isinstance(node.func, ast.Attribute) and scope.kind(node.func.value, before) == INSTANT:
            if node.func.attr in DAY_METHODS:
                self.report(node, f".{node.func.attr}() takes a day from the real clock")
            elif node.func.attr == "strftime" and node.args and _date_only(getattr(node.args[0], "value", None)):
                self.report(node, ".strftime() takes a day from the real clock")
        self._clock_setter(node, name)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            if isinstance(target, ast.Attribute) and target.attr in CLOCK_NAMES:
                self._set_clock(node, target.attr, node.value)
        self.generic_visit(node)

    def _clock_setter(self, node: ast.Call, name: str) -> None:
        """``setattr(module, "utc_now", value)``, ``setattr("a.b.utc_now", value)`` and ``patch`` forms."""

        if name.rsplit(".", 1)[-1] not in {"setattr", "patch", "object"}:
            return
        arguments = list(node.args)
        for index, argument in enumerate(arguments[:2]):
            text = getattr(argument, "value", None)
            if not isinstance(text, str) or text.rsplit(".", 1)[-1] not in CLOCK_NAMES:
                continue
            values = [*arguments[index + 1:index + 2],
                      *(item.value for item in node.keywords
                        if item.arg in {"value", "new", "return_value", "side_effect"})]
            for value in values:
                self._set_clock(node, text.rsplit(".", 1)[-1], value)
            return

    def _set_clock(self, node: ast.AST, clock: str, value: ast.AST) -> None:
        scope = self.scope
        inner = scope.inside(value.args, []) if isinstance(value, ast.Lambda) else scope
        calls = ast.walk(value.body) if isinstance(value, ast.Lambda) else ()
        if (scope.kind(value, self.before) or scope.real_function(value)
                or any(isinstance(item, ast.Call) and (inner.instant_call(item, self.before)
                                                       or inner.qualified(item.func) in DAY_CALLS)
                       for item in calls)):
            self.report(node, f"sets {clock} to a clock that reads the real clock")


def _exempt_lines(source: str) -> tuple[dict[int, str], set[int]]:
    reasons, comment_only = {}, set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.COMMENT:
            continue
        line = token.start[0]
        if not token.line[:token.start[1]].strip():
            comment_only.add(line)
        match = EXEMPTION.search(token.string)
        if match:
            reasons[line] = match.group(1)
    return reasons, comment_only


def _exemption(node: ast.AST, helpers: list, reasons: dict[int, str], comment_only: set[int]) -> str | None:
    lines = list(range(node.lineno, node.end_lineno + 1))
    above = [node.lineno]
    for helper in helpers:
        lines.append(helper.lineno)
        above.append(min([helper.lineno, *(item.lineno for item in helper.decorator_list)]))
    for first in above:  # the comment block directly above a statement or a function
        line = first - 1
        while line in comment_only:
            lines.append(line)
            line -= 1
    return next((reasons[line] for line in lines if line in reasons), None)


def read_source(source: str, path: str = "<source>") -> tuple[list[Finding], list[Finding]]:
    """Return the findings of one file, and apart from them those that a comment exempts."""

    tree = ast.parse(source)
    reader = _Reader(tree)
    reader.visit(tree)
    reasons, comment_only = _exempt_lines(source)
    refused, exempted = [], []
    for node, what, helpers in reader.found:
        reason = _exemption(node, helpers, reasons, comment_only)
        finding = Finding(path, node.lineno, what, reason)
        (refused if reason is None else exempted).append(finding)
    def by_line(item: Finding) -> tuple[int, str]:
        return item.line, item.what

    return sorted(set(refused), key=by_line), sorted(set(exempted), key=by_line)


def read_tests(root: Path) -> tuple[list[Finding], list[Finding]]:
    """``read_source`` over every Python file of the test folder ``root``."""

    refused, exempted = [], []
    for file in sorted(root.rglob("*.py")):
        found, excused = read_source(file.read_text(encoding="utf-8"), file.relative_to(root.parent).as_posix())
        refused += found
        exempted += excused
    return refused, exempted
