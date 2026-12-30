"""Find test code that takes a calendar day or year from the real clock.

A day taken from the real clock changes with the date, so a test that builds its data or its clock from it
can pass on one day and fail on another. This check reads the source text only, so its own result does not
change with the date. It follows values through local and module names and through the helpers of the same
file; it cannot follow a clock that another module's function reads, or a time that the product or the
database stored.

A statement that has to use the real day says why in a comment on its line or directly above it:
``# real clock: <reason>``. The ways this check covers are listed in ``tests/README.md``.
"""

from __future__ import annotations

import ast
import io
import re
import tokenize
from dataclasses import dataclass
from pathlib import Path

# What an expression takes from the real clock: the time, a text of it, the time passed since a fixed
# date, or a calendar day or year. The first of these wins where an expression holds several.
INSTANT, TEXT, SPAN, DAY = "instant", "text", "span", "day"
KINDS = (INSTANT, TEXT, SPAN, DAY)
CLOCK_NAMES = frozenset({"utc_now", "utcnow", "working_today", "_working_today", "_planning_start"})
INSTANT_CALLS = frozenset({"datetime.datetime.now", "datetime.datetime.utcnow", "time.time", "time.time_ns"})
STRUCT_CALLS = frozenset({"time.localtime", "time.gmtime"})
DAY_CALLS = frozenset({"datetime.date.today", "datetime.datetime.today"})
WORKING_TODAY = "app.services.work_metrics.working_today"
# The clock that the working day is read from: every test starts with it fixed.
WORKING_CLOCK = "app.services.work_metrics.utc_now"
# The clocks from which the product takes the day of work in a test.
DAY_CLOCKS = frozenset({"app.services.work_metrics", "app.services.agent_work_service"})
DAY_ATTRIBUTES = frozenset({"year", "month", "day", "tm_year", "tm_mon", "tm_mday", "tm_yday"})
DAY_METHODS = frozenset({"date", "toordinal", "weekday", "isoweekday", "isocalendar", "timetuple", "utctimetuple"})
CUTS = frozenset({"split", "rsplit", "partition", "rpartition"})
PARSERS = frozenset({"datetime.date.fromisoformat", "datetime.datetime.fromisoformat", "datetime.datetime.strptime"})
DAY_FROM_NUMBER = frozenset({"datetime.date.fromtimestamp", "datetime.date.fromordinal"})
# A text of a time is cut at one of these to leave its day; None is a split at white space.
DAY_SEPARATORS = frozenset({None, "T", " ", "-"})
# Calls whose result holds what their arguments hold.
PASS_THROUGH = frozenset({"app.utils.time.as_utc", "datetime.datetime.combine", "datetime.timedelta",
                          "int", "float", "min", "max", "sorted", "reversed", "list", "tuple", "set",
                          "enumerate", "zip", "iter", "next"})
# Methods that hand out what a list or dictionary holds, and those that put something into one.
HANDS_OUT = frozenset({"items", "values", "get", "pop", "copy"})
PUTS_IN = frozenset({"append", "add", "extend"})
SQL_CALLS = frozenset({"text", "exec_driver_sql", "execute"})
SQL_TODAY = re.compile(r"(?i)\bcurrent_date\b|\bdate\s*\(\s*'now'|(\bnow\s*\(\s*\)|\bcurrent_timestamp)\s*::\s*date")
FROM_TIMESTAMP = frozenset({"datetime.datetime.fromtimestamp", "datetime.datetime.utcfromtimestamp"})
DAY_SECONDS = 86400
UNIT_SECONDS = {"weeks": 7 * DAY_SECONDS, "days": DAY_SECONDS, "hours": 3600, "minutes": 60, "seconds": 1,
                "milliseconds": 0.001, "microseconds": 0.000001}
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


def _format_kind(value: object) -> str | None:
    """What a time formatted with ``value`` still holds of its day."""

    if _date_only(value):
        return DAY
    directives = set(re.findall(r"%-?(.)", value)) if isinstance(value, str) else set()
    return TEXT if directives & DATE_DIRECTIVES or not isinstance(value, str) else None


def _constant(node: ast.AST | None) -> object:
    return node.value if isinstance(node, ast.Constant) else None


def _names(target: ast.AST):
    """The names that an assignment, loop or ``with`` target binds or writes into."""

    if isinstance(target, (ast.Tuple, ast.List)):
        for element in target.elts:
            yield from _names(element)
        return
    while isinstance(target, (ast.Subscript, ast.Starred)):
        target = target.value
    if isinstance(target, ast.Name):
        yield target.id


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
    fixed_names: set[str]  # names bound to a written day or time
    present: dict[str, float]  # names bound to the present time, to the seconds that it was moved
    functions: dict[str, ast.AST]  # names of the file's own functions and lambdas, to their definitions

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
                return DAY if self.kind(node.value, before) not in {None, SPAN} else None
            return None
        if isinstance(node, ast.Lambda):
            return self.inside(node.args, []).kind(node.body, before)
        if isinstance(node, ast.Subscript):
            return self.kind(node.value, before)
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Sub):
                left, right = self.kind(node.left, before), self.kind(node.right, before)
                if left and right:
                    return None  # the time passed between two readings of the clock
                if (left in {INSTANT, DAY} and self.fixed(node.right)) or (
                        right in {INSTANT, DAY} and self.fixed(node.left)):
                    return SPAN
            if self.added_to_a_date(node, before):
                return DAY
            if (isinstance(node.op, ast.Mod) and isinstance(_constant(node.left), str)
                    and self.kind(node.right, before) == INSTANT):
                return TEXT
            return self._first([node.left, node.right], before)
        if isinstance(node, ast.BoolOp):
            return self._first(node.values, before)
        if isinstance(node, ast.IfExp):
            return self._first([node.body, node.orelse], before)
        if isinstance(node, (ast.Await, ast.NamedExpr, ast.Starred)):
            return self.kind(node.value, before)
        if isinstance(node, ast.FormattedValue):
            inner = self.kind(node.value, before)
            if inner != INSTANT:
                return inner
            spec = node.format_spec
            return _format_kind("".join(str(_constant(item) or "") for item in spec.values)) if spec else TEXT
        if isinstance(node, ast.Dict):
            return self._first(node.values, before)
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            return self._first(node.elts, before)
        if isinstance(node, ast.JoinedStr):
            return self._first([item for item in node.values if isinstance(item, ast.FormattedValue)], before)
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
            return self.kind(node.elt, before)
        return None

    def _first(self, nodes: list, before: bool) -> str | None:
        found = [self.kind(node, before) for node in nodes]
        return next((kind for kind in KINDS if kind in found), None)

    def fixed(self, node: ast.AST) -> bool:
        """Whether ``node`` is a written day or time, which does not move with the clock."""

        if isinstance(node, ast.Name):
            return node.id in self.fixed_names
        if isinstance(node, ast.BinOp):  # a written day, moved by a written duration
            return any(self.fixed(written) and self._written_duration(moved)
                       for written, moved in ((node.left, node.right), (node.right, node.left)))
        if not isinstance(node, ast.Call):
            return False
        name = self.qualified(node.func)
        if name in {"datetime.date", "datetime.datetime"}:
            return bool(node.args) and all(isinstance(item, ast.Constant) for item in node.args)
        if name in PARSERS:
            return isinstance(_constant(node.args[0] if node.args else None), str)
        return isinstance(node.func, ast.Attribute) and self.fixed(node.func.value)

    def _written_duration(self, node: ast.AST) -> bool:
        return (isinstance(node, ast.Call) and self.qualified(node.func) == "datetime.timedelta"
                and all(isinstance(item, ast.Constant) for item in [*node.args, *(word.value for word in node.keywords)]))

    def database_day(self, node: ast.Call) -> bool:
        """Whether ``node`` asks the database for its current date."""

        name = self.qualified(node.func)
        short = node.func.attr if isinstance(node.func, ast.Attribute) else name.rsplit(".", 1)[-1]
        if name.startswith("sqlalchemy.") and name.endswith("func.current_date"):
            return True
        if name.startswith("sqlalchemy.") and name.endswith(("func.date", ".extract")):
            return any(_constant(item) == "now" or (isinstance(item, ast.Call)
                       and self.qualified(item.func).endswith("func.now")) for item in node.args)
        return short in SQL_CALLS and any(
            isinstance(item, ast.Constant) and isinstance(item.value, str) and SQL_TODAY.search(item.value)
            for item in node.args)

    def cut_text(self, node: ast.Call, before: bool) -> bool:
        """Whether ``node`` splits the day out of a text of the real clock's time."""

        if not (isinstance(node.func, ast.Attribute) and node.func.attr in CUTS):
            return False
        separator = node.args[0] if node.args else next(
            (item.value for item in node.keywords if item.arg == "sep"), None)
        return (_constant(separator) in DAY_SEPARATORS
                and self.kind(node.func.value, before) == TEXT)

    def formats(self, node: ast.Call, before: bool) -> bool:
        """Whether ``node`` is ``"...".format(value)`` of the real clock's time."""

        return (isinstance(node.func, ast.Attribute) and node.func.attr == "format"
                and isinstance(_constant(node.func.value), str)
                and self._first([*node.args, *(word.value for word in node.keywords)], before) == INSTANT)

    def added_to_a_date(self, node: ast.BinOp, before: bool) -> bool:
        """Whether ``node`` adds the real clock's time, or time counted from it, to a written date."""

        return isinstance(node.op, ast.Add) and any(
            self.fixed(written) and self.kind(moving, before) in {INSTANT, SPAN, DAY}
            for written, moving in ((node.left, node.right), (node.right, node.left)))

    def unbound_method(self, node: ast.Call, before: bool) -> str:
        """The method of ``date.method(value)``, where ``value`` comes from the real clock."""

        owner, _, method = self.qualified(node.func).rpartition(".")
        if (owner in {"datetime.date", "datetime.datetime"} and method in DAY_METHODS
                and node.args and self.kind(node.args[0], before) == INSTANT):
            return method
        return ""

    def _method_kind(self, owner: str | None, method: str, node: ast.Call, before: bool,
                     form: ast.AST | None) -> str | None:
        if owner and method in HANDS_OUT:
            return owner
        if owner == INSTANT:
            if method in {"astimezone", "replace", "timestamp"}:
                return INSTANT
            if method == "isoformat":
                return TEXT
            if method == "strftime":
                return _format_kind(_constant(form))
            if method in DAY_METHODS:
                return DAY
        if owner == TEXT:
            if method in CUTS:
                return DAY if self.cut_text(node, before) else TEXT
            return TEXT if method == "replace" else None
        if owner == SPAN:
            return DAY if method == "total_seconds" else None
        if owner == DAY and method in DAY_METHODS | {"replace", "strftime", "isoformat"}:
            return DAY
        return None

    def _call_kind(self, node: ast.Call, before: bool) -> str | None:
        name = self.qualified(node.func)
        if self.instant_call(node, before):
            return INSTANT
        if name in DAY_CALLS:
            return DAY
        arguments = [*node.args, *(item.value for item in node.keywords)]
        if name == WORKING_TODAY:
            return DAY if self._working_today_reads_the_real_clock(node, before) else None
        if name in STRUCT_CALLS:
            return INSTANT if self._first(arguments, before) else None
        if name in DAY_FROM_NUMBER:
            return DAY if self._first(arguments, before) else None
        if name in PARSERS:
            return INSTANT if self._first(arguments[:1], before) else None
        if name in FROM_TIMESTAMP:
            return INSTANT if self._first(arguments, before) else None
        if name == "time.strftime" and node.args:
            real = len(node.args) == 1 or self.kind(node.args[1], before)
            return _format_kind(_constant(node.args[0])) if real else None
        if name in PASS_THROUGH:
            return self._first(arguments, before)
        if name == "dict":  # a time as it is; a scripted server's payload holds texts, which are its data
            found = self._first(arguments, before)
            return found if found in {INSTANT, DAY} else None
        if name in {"str", "format"}:
            inner = self._first(node.args[:1], before)
            if inner != INSTANT:
                return inner
            return _format_kind(_constant(node.args[1])) if len(node.args) > 1 else TEXT
        if self.formats(node, before):
            shape = _constant(node.func.value)
            return _format_kind(shape) if "%" in shape else TEXT
        owner, _, method = name.rpartition(".")  # strftime and isoformat called on the class
        if (owner in {"datetime.date", "datetime.datetime"} and method in {"strftime", "isoformat"}
                and node.args and self.kind(node.args[0], before) == INSTANT):
            return self._method_kind(INSTANT, method, node, before, node.args[1] if len(node.args) > 1 else None)
        if isinstance(node.func, ast.Name):
            return self.kinds.get(node.func.id)
        if isinstance(node.func, ast.Attribute):
            owner = self.kind(node.func.value, before)
            return self._method_kind(owner, node.func.attr, node, before, self._format_of(node))
        return None

    @staticmethod
    def _format_of(node: ast.Call) -> ast.AST | None:
        return node.args[0] if node.args else next(
            (word.value for word in node.keywords if word.arg == "format"), None)

    def _working_today_reads_the_real_clock(self, node: ast.Call, before: bool) -> bool:
        instant = node.args[1] if len(node.args) > 1 else next(
            (item.value for item in node.keywords if item.arg == "now"), None)
        return self.kind(instant, before) is not None if instant is not None else before

    def shift(self, node: ast.AST, running: bool = False) -> float | None:
        """By how many seconds ``node`` is the present time moved, or None if it is not that.

        Only a shift written out in numbers counts. With ``running`` the time must also be read anew on
        every call, not once and kept.
        """

        if isinstance(node, (ast.Name, ast.Attribute)) and self.real_function(node):
            return None if self.qualified(node) in DAY_CALLS else 0
        if isinstance(node, ast.Lambda):
            return self.inside(node.args, []).shift(node.body, running)
        if isinstance(node, ast.Call):
            if self.instant_call(node, False):
                return 0
            if isinstance(node.func, ast.Attribute) and node.func.attr in {"replace", "astimezone"}:
                if not {"year", "month", "day", "hour"} & {item.arg for item in node.keywords}:
                    return self.shift(node.func.value, running)
            return None
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
            base, moved = self.shift(node.left, running), self.seconds(node.right)
            if base is None or moved is None:
                return None
            return base + moved if isinstance(node.op, ast.Add) else base - moved
        if running:
            return None
        if isinstance(node, ast.Name):
            return self.present.get(node.id)
        if isinstance(node, ast.Subscript):
            return self.shift(node.value)
        if isinstance(node, ast.Dict):
            shifts = [self.shift(item) for item in node.values]
            return None if not shifts or None in shifts else max(shifts, key=abs)
        return None

    def number(self, node: ast.AST) -> float | None:
        """A number written out, or a product of such numbers, as in ``24 * 3600``."""

        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            left, right = self.number(node.left), self.number(node.right)
            return None if left is None or right is None else left * right
        return _constant(node) if isinstance(_constant(node), (int, float)) else None

    def seconds(self, node: ast.AST) -> float | None:
        """The length of a ``timedelta`` written out in numbers."""

        if not (isinstance(node, ast.Call) and self.qualified(node.func) == "datetime.timedelta" and not node.args):
            return None
        total = 0.0
        for word in node.keywords:
            sign, value = 1, word.value
            if isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.USub):
                sign, value = -1, value.operand
            if word.arg not in UNIT_SECONDS or not isinstance(_constant(value), (int, float)):
                return None
            total += sign * UNIT_SECONDS[word.arg] * value.value
        return total

    def reads_a_clock(self, node: ast.AST, before: bool) -> bool:
        """Whether something inside ``node`` calls the real clock."""

        return any(isinstance(item, ast.Call) and (self.instant_call(item, before)
                                                   or self.qualified(item.func) in DAY_CALLS)
                   for item in ast.walk(node))

    @staticmethod
    def _day_slice(node: ast.Subscript) -> bool:
        cut = node.slice
        return (isinstance(cut, ast.Slice) and (cut.lower is None or isinstance(cut.lower, ast.Constant))
                and isinstance(cut.upper, ast.Constant) and isinstance(cut.upper.value, int)
                and 0 < cut.upper.value <= 10)

    def inside(self, arguments: ast.arguments | None, body: list[ast.stmt],
               given: dict[str, str] | None = None) -> Scope:
        """The scope of a function (or lambda) body: its own names hide the outer ones.

        ``given`` is what the parameters that pytest fills from fixtures hold.
        """

        nodes = list(_own_nodes(body))
        bound = {node.id for node in nodes if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
        if arguments is not None:
            bound |= {item.arg for item in [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs,
                                            *filter(None, [arguments.vararg, arguments.kwarg])]}
        scope = Scope({key: value for key, value in self.names.items() if key not in bound},
                      {key: value for key, value in self.kinds.items() if key not in bound},
                      self.fixed_names - bound,
                      {key: value for key, value in self.present.items() if key not in bound},
                      {key: value for key, value in self.functions.items() if key not in bound})
        scope.kinds.update(given or {})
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
        for node in nodes:  # the file's own function or value hides the one it imported
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.names.pop(node.name, None)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    for name in _names(target):
                        self.names.pop(name, None)
        for node in reversed(nodes):  # in source order: another name for a clock
            if (isinstance(node, ast.Assign) and isinstance(node.value, (ast.Name, ast.Attribute))
                    and self.real_function(node.value)):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        self.names[target.id] = self.qualified(node.value)
        for node in reversed(nodes):
            if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
                for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                    if isinstance(target, ast.Name):
                        if self.fixed(node.value):
                            self.fixed_names.add(target.id)
                        if (moved := self.shift(node.value)) is not None:
                            self.present[target.id] = moved
                        if isinstance(node.value, ast.Lambda):
                            self.functions[target.id] = node.value
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.functions[node.name] = node
        changed = True
        while changed:  # until a chain of names, in any order, has settled
            changed = False
            for node in nodes:
                for name, kind in self._bindings(node):
                    known = self.kinds.get(name)
                    if kind and (known is None or KINDS.index(kind) < KINDS.index(known)):
                        self.kinds[name] = kind
                        changed = True

    def _bindings(self, node: ast.AST):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            inner = self.inside(node.args, node.body)
            for item in _own_nodes(node.body):
                if isinstance(item, (ast.Return, ast.Yield)):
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
                for name in _names(target):
                    yield name, self.kind(node.value)
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in PUTS_IN
              and isinstance(node.func.value, ast.Name)):
            yield node.func.value.id, self._first(node.args, False)
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
            for name in _names(node.target):
                yield name, self.kind(node.iter)
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            for item in node.items:
                if item.optional_vars is None:
                    continue
                entered = item.context_expr
                given = [*entered.args, *(word.value for word in entered.keywords)] if isinstance(
                    entered, ast.Call) else []
                for name in _names(item.optional_vars):
                    yield name, self.kind(entered) or self._first(given, False)


class _Reader(ast.NodeVisitor):
    def __init__(self, tree: ast.Module) -> None:
        self.scope = Scope({}, {}, set(), {}, {})
        self.scope.learn(list(_own_nodes(tree.body)))
        self.fixtures = self._fixtures(tree)
        self.before = True  # module and class bodies run while tests are collected
        self.found: list[tuple[ast.AST, str]] = []

    def _fixture(self, node) -> ast.AST | None:
        """The decorator that makes ``node`` a fixture, if one does."""

        for item in node.decorator_list:
            if self.scope.qualified(item.func if isinstance(item, ast.Call) else item).endswith("fixture"):
                return item
        return None

    def _fixtures(self, tree: ast.Module) -> dict[str, str]:
        """What the fixtures of this file take from the real clock, by the name that a test asks for."""

        found = [(node, self._fixture(node)) for node in ast.walk(tree)
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        found = [(node, decorator) for node, decorator in found if decorator is not None]
        kinds: dict[str, str] = {}
        for _ in found:  # a fixture may take another one, written later
            for node, decorator in found:
                name = next((_constant(word.value) for word in getattr(decorator, "keywords", [])
                             if word.arg == "name"), node.name)
                inner = self.scope.inside(node.args, node.body, self._given(node, kinds))
                values = [item.value for item in _own_nodes(node.body)
                          if isinstance(item, (ast.Return, ast.Yield)) and item.value is not None]
                if kind := inner._first(values, False):
                    kinds[name] = kind
        return kinds

    def _given(self, node, fixtures: dict[str, str]) -> dict[str, str]:
        """The parameters of a test or fixture that pytest fills from one of those fixtures."""

        if not (node.name.startswith("test") or self._fixture(node) is not None):
            return {}
        parametrized = set()
        for item in node.decorator_list:
            if isinstance(item, ast.Call) and self.scope.qualified(item.func).endswith("parametrize") and item.args:
                names = item.args[0]
                for value in names.elts if isinstance(names, (ast.Tuple, ast.List)) else [names]:
                    parametrized |= {name.strip() for name in str(_constant(value)).split(",")}
        positional = [*node.args.posonlyargs, *node.args.args]
        asked = positional[:len(positional) - len(node.args.defaults)] + node.args.kwonlyargs
        return {item.arg: fixtures[item.arg] for item in asked
                if item.arg in fixtures and item.arg not in parametrized}

    def report(self, node: ast.AST, what: str) -> None:
        self.found.append((node, what))

    def generic_visit(self, node: ast.AST) -> None:
        for _, value in ast.iter_fields(node):
            if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                self._block(value)
                continue
            for item in value if isinstance(value, list) else [value]:
                if isinstance(item, ast.AST):
                    self.visit(item)

    def _block(self, statements: list[ast.stmt]) -> None:
        """Statements in their order: a name set to a written time is no longer the real clock's."""

        kinds = self.scope.kinds
        before_the_block = dict(kinds)
        for statement in statements:
            self.visit(statement)
            if isinstance(statement, (ast.Assign, ast.AnnAssign)) and statement.value is not None:
                targets = statement.targets if isinstance(statement, ast.Assign) else [statement.target]
                for target in targets:
                    if isinstance(target, ast.Name):
                        if self.scope.fixed(statement.value):
                            kinds.pop(target.id, None)
                        elif kind := self.scope.kind(statement.value, self.before):
                            kinds[target.id] = kind
        kinds.clear()
        kinds.update(before_the_block)

    def _visit_function(self, node) -> None:
        outer_scope, outer_before = self.scope, self.before
        self.before = True
        for item in [*node.decorator_list, *node.args.defaults, *filter(None, node.args.kw_defaults)]:
            self.visit(item)
        self.before = node.name.startswith("pytest_") or self._wide_fixture(node)
        self.scope = outer_scope.inside(node.args, node.body, self._given(node, self.fixtures))
        self._block(node.body)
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
        if isinstance(node.ctx, ast.Load):
            name = self.scope.qualified(node)
            if name in DAY_CALLS:  # also where it is passed on as a function
                self.report(node, f"{name.split('.', 1)[1]}() takes a day from the real clock")
            elif node.attr in DAY_ATTRIBUTES and self.scope.kind(node.value, self.before) == INSTANT:
                self.report(node, f"takes the {node.attr} of the real clock")
            elif node.attr == "days" and self.scope.kind(node.value, self.before) == SPAN:
                self.report(node, "counts the days from a fixed date to the real clock")
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> None:
        if self.scope._day_slice(node) and self.scope.kind(node.value, self.before) == TEXT:
            self.report(node, "cuts the day out of the real clock's time")
        self.generic_visit(node)

    def visit_FormattedValue(self, node: ast.FormattedValue) -> None:
        spec = node.format_spec
        text = "".join(str(getattr(item, "value", "")) for item in spec.values) if spec else ""
        if _date_only(text) and self.scope.kind(node.value, self.before) == INSTANT:
            self.report(node, "formats the day of the real clock")
        self.generic_visit(node)

    def visit_BinOp(self, node: ast.BinOp) -> None:
        if self.scope.added_to_a_date(node, self.before):
            self.report(node, "counts the days from a fixed date to the real clock")
        elif (isinstance(node.op, (ast.Div, ast.FloorDiv))
              and DAY_SECONDS in (self.scope.number(node.right), self.scope.seconds(node.right))
              and self.scope.kind(node.left, self.before) in {INSTANT, SPAN}):
            self.report(node, "counts days from the real clock's time")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        scope, before = self.scope, self.before
        name = scope.qualified(node.func)
        arguments = [*node.args, *(item.value for item in node.keywords)]
        owner = scope.kind(node.func.value, before) if isinstance(node.func, ast.Attribute) else None
        method = node.func.attr if isinstance(node.func, ast.Attribute) else ""
        unbound = scope.unbound_method(node, before)
        formatting = method == "strftime" or name in {"format", "time.strftime"} or scope.formats(node, before)
        if scope.database_day(node):
            self.report(node, "takes the current date of the database")
        elif name in DAY_FROM_NUMBER and any(scope.kind(item, before) for item in arguments):
            self.report(node, f"date.{name.rsplit('.', 1)[1]}() of the real clock takes a day from it")
        elif formatting and scope.kind(node, before) == DAY:
            self.report(node, "formats the day of the real clock")
        elif name == WORKING_TODAY and scope._working_today_reads_the_real_clock(node, before):
            self.report(node, "working_today() reads the real clock here: the instant comes from it, or the "
                              "line runs before the test's working day is set")
        elif unbound or (owner == INSTANT and method in DAY_METHODS):
            self.report(node, f".{unbound or method}() takes a day from the real clock")
        elif owner == SPAN and method == "total_seconds":
            self.report(node, "counts the days from a fixed date to the real clock")
        elif scope.cut_text(node, before):
            self.report(node, "splits the day out of a text of the real clock's time")
        self._clock_setter(node, name)
        for word in node.keywords:
            if word.arg == "clock":
                self._handed_clock(word.value)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            if isinstance(target, ast.Attribute) and target.attr in CLOCK_NAMES:
                self._set_clock(node, self.scope.qualified(target.value), target.attr, node.value)
        self.generic_visit(node)

    def _handed_clock(self, value: ast.AST) -> None:
        """``clock=`` a lambda or a function of this file that answers with a real time read earlier.

        Such a clock never reads the real one again, so no check can see it while the test runs.
        """

        definition = self.scope.functions.get(value.id) if isinstance(value, ast.Name) else value
        if isinstance(definition, ast.Lambda):
            inner = self.scope.inside(definition.args, [])
            answers = [definition.body]
        elif isinstance(definition, (ast.FunctionDef, ast.AsyncFunctionDef)):
            inner = self.scope.inside(definition.args, definition.body)
            answers = [item.value for item in _own_nodes(definition.body) if isinstance(item, ast.Return)]
        else:
            return
        if not inner.reads_a_clock(definition, self.before) and inner._first(answers, False):
            self.report(value, "hands a real time, read once, over as a clock")

    def _clock_setter(self, node: ast.Call, name: str) -> None:
        """``setattr(module, "utc_now", value)``, ``setattr("a.b.utc_now", value)`` and ``patch`` forms."""

        if name.rsplit(".", 1)[-1] not in {"setattr", "patch", "object"}:
            return
        arguments = list(node.args)
        for index, argument in enumerate(arguments[:2]):
            text = getattr(argument, "value", None)
            if not isinstance(text, str) or text.rsplit(".", 1)[-1] not in CLOCK_NAMES:
                continue
            owner, _, clock = text.rpartition(".")
            if not owner and index:
                owner = self.scope.qualified(arguments[0])
            values = [*arguments[index + 1:index + 2],
                      *(item.value for item in node.keywords
                        if item.arg in {"value", "new", "return_value", "side_effect"})]
            for value in values:
                self._set_clock(node, owner, clock, value)
            return

    def _set_clock(self, node: ast.AST, owner: str, clock: str, value: ast.AST) -> None:
        scope = self.scope
        # Moving a service's clock by less than a day is how lease and expiry tests keep real time. The work
        # service may only get a running clock: the guard then keeps the fixed day for its work.
        if (clock in {"utc_now", "utcnow"} and owner.startswith("app.services.")
                and owner != WORKING_CLOCK.rsplit(".", 1)[0]
                and (moved := scope.shift(value, running=owner in DAY_CLOCKS)) is not None
                and abs(moved) < DAY_SECONDS):
            return
        inner = scope.inside(value.args, []) if isinstance(value, ast.Lambda) else scope
        if (scope.kind(value, self.before) or scope.real_function(value)
                or (isinstance(value, ast.Lambda) and inner.reads_a_clock(value.body, self.before))):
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


def _exemption(node: ast.AST, reasons: dict[int, str], comment_only: set[int]) -> str | None:
    """A reason on the lines of the expression, or in the comment block directly above it."""

    lines = list(range(node.lineno, node.end_lineno + 1))
    line = node.lineno - 1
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
    for node, what in reader.found:
        reason = _exemption(node, reasons, comment_only)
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
