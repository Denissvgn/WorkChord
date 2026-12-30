"""Notice a request that locks rows in an order that can deadlock on PostgreSQL.

``conftest.py`` switches this on for every test. It reads the statements that requests send, on SQLite and
PostgreSQL, so no race is needed: a test that sends a request checks what that request does. A row counts as
locked by ``UPDATE`` and ``DELETE``, by a read ``FOR UPDATE`` or ``FOR SHARE``, and by an insert that names it in a
foreign key, which PostgreSQL turns into ``FOR KEY SHARE``. The rules, from ``docs/database-runtime-policy.md``:

1. The shared planning row is never asked for after a task.
2. An iteration is not locked after a task. Under the planning lock this means a lock that excludes others, of
   an iteration that was not held before; without the planning lock also an insert that names one.
3. A project that is locked ``FOR UPDATE`` is not followed by a task or an iteration that was not held. This is
   what allows every command to name its project last.
4. Without the planning lock a project is not locked by a read after a task.
5. A task or an agent that is locked ``FOR UPDATE`` or deleted is not followed by a lock of a run that was not
   held: a read, a write, or an insert that names one. A run event holds its run and then names the task and the
   agent, and it never takes the planning lock, so this counts under the planning lock too.
6. A task is not locked after an agent that is held for a write, or after an assignment or a run that is held. An
   agent ``FOR SHARE`` does not count: a usage report holds it like that too, and the two do not wait for each other.
   Under the planning lock the late task is excused when the request holds the iteration of that task
   ``FOR UPDATE``: a usage report takes the iteration before the task, so it cannot have the task meanwhile.
7. Without the planning lock a task is not locked after a task with a higher id.

In rules 6 and 7 a task counts as locked by a read ``FOR SHARE`` or stronger, a write and a deletion, and as held
before only when it was held for a write. A write that chooses its tasks by something else than their ids counts as
a lock of a new task in rule 6.

A lock ``NOWAIT`` cannot wait, so it never breaks a rule as the late one. The row counts as held afterwards: a later
lock that waits is judged by it.

A place that breaks a rule for a known reason stands in ``KNOWN``. A second wrong order of the same rule inside a
listed function passes unnoticed, and so does a listed function that has stopped breaking its rule.

What counts of a request:

- A request to a web application counts from its first statement to its last: middleware, dependencies, the route
  function, what is flushed and committed when the transaction ends after the route returned, a response that is
  streamed, background work after the response, and tasks that the request starts. It counts the same when a test
  replaces ``get_db``. A finding names the method, the path and the route function.
- The sign-in, ``enforce_http_authority``, is left out. It may take the locks in ``NOT_COUNTED_AT_SIGN_IN`` and no
  other. A PM agent's sign-in takes the planning lock, but the same route called by a person does not have it, so a
  route must be in order without it.
- Any other lock of a watched row that a request takes and that would not be counted is a finding of its own. So a
  gap of this kind shows itself in the first test that reaches it.
- An MCP tool counts from the tool function to the commit, its sign-in included. So there the check lets a PM
  agent's request pass where rules 2 and 4 would find the same command of another caller.
- A route function that a test calls without a request counts while it runs. Everything else that a test does by
  itself does not count.

The check knows the seven rules and no more. A request can break the order in a way that it does not notice:

- Under the planning lock with an iteration held ``FOR UPDATE``: a task of no such iteration, for example of the
  backlog, that is written after an agent, an assignment or a run by a condition other than its id.
- Two tasks out of the order of their ids under the planning lock, in one statement, or when a statement chooses
  them by something else than their ids.
- A stronger lock of a task that is held already: from ``FOR SHARE`` to a write without an agent, assignment or run
  in between, which two equal requests can wait for in a circle, and from a write to ``FOR UPDATE`` or a deletion.
- A task ``FOR KEY SHARE``, as by an insert that names it, after an agent or a run. A run event does this, and it is
  harmless while the commands that lock a run after a task or an agent keep rule 5.
- The planning row, a project or an iteration after an agent, an assignment or a run, when no task is held.
- The order of agents, assignments and runs among themselves, beyond rules 5 and 6.
- Locks of supplier and team rows, and of every other table that is not in ``ROWS``.
- Locks by triggers and cascades; the rows that PostgreSQL locks when a transaction writes one row a second time;
  table locks; a wait for a unique key; a lock written as SQL text.
- What a second connection of the same request holds: each connection is judged alone.
- A row that is not known by its id. The ids are the statement's parameters that are named like one. A lock through a
  join, or by a condition such as ``id != x``, can so be taken for the lock of another row.
- What the sign-in holds, as above.
- A service that no route calls, such as one of a worker or of the command line, and one that a test calls directly,
  because the test's own session can carry changes from before the call. The same holds for changes that a request
  leaves in a session of the test, when the test ends that transaction after the request.
- A route that no test calls, or a branch of it that no test reaches.

On SQLite a write that changes nothing takes the writer slot of the database and is not counted as a row lock. A row
that the transaction itself created is not counted either, because nobody else can hold it.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
import inspect
from pathlib import Path
import re
import sys
from typing import Any

import fastapi
import greenlet
import starlette
from starlette.applications import Starlette
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Mapper
from sqlalchemy.sql.elements import RollbackToSavepointClause, SavepointClause

import app
from app.database import Base

APPLICATION = str(Path(app.__file__).parent) + "/"
ENTRIES = (APPLICATION + "routers/", APPLICATION + "mcp")
FRAMEWORK = tuple(str(Path(module.__file__).parent) + "/" for module in (fastapi, starlette))
ROWS = ("planning_state", "projects", "iterations", "tasks", "agent_actors", "agent_task_assignments", "agent_runs")
KEY_SHARE, SHARE, NO_KEY_UPDATE, UPDATE = range(1, 5)
STRENGTHS = {KEY_SHARE: "FOR KEY SHARE", SHARE: "FOR SHARE", NO_KEY_UPDATE: "FOR NO KEY UPDATE", UPDATE: "FOR UPDATE"}
WRITE = re.compile(r"\s*(UPDATE|DELETE FROM|INSERT INTO|INSERT OR IGNORE INTO)\s+(?:\w+\.)?(\w+)")
SQLITE_WRITER_SLOT = re.compile(r"\s*UPDATE (tasks|projects|agent_actors|agent_runs) SET id ?= ?(?:\1\.)?id\b")

PLANNING_AFTER_TASK = "planning after task"
ITERATION_AFTER_TASK = "iteration after task"
PROJECT_BEFORE_TASK = "project FOR UPDATE before task"
PROJECT_AFTER_TASK = "project after task"
RUN_AFTER_UPDATE = "run after task or agent FOR UPDATE"
TASK_AFTER_HOLDER = "task after agent, assignment or run"
TASK_AFTER_HIGHER_TASK = "task after a task with a higher id"
NOT_COUNTED = "a request takes a lock that this check does not count"

# The dependency that signs a request in, and the locks that it may take without being counted.
SIGN_IN = ("http_authority.py", "enforce_http_authority")
NOT_COUNTED_AT_SIGN_IN = {
    ("planning_state", NO_KEY_UPDATE): "A PM agent's command takes it. The same route called by a person does not have it.",
    ("agent_actors", SHARE): "A PM agent's command keeps its agent. Rule 6 would not count it either.",
    ("agent_actors", KEY_SHARE): "The first contact of an agent creates a principal that names it.",
}

# (file, function) that is running, the rule that it breaks, and why that is accepted.
KNOWN = {
    ("review_evidence.py", "record_review_evidence"): (PROJECT_AFTER_TASK, (
        "Evidence attestation locks the task and then keeps the project FOR SHARE. It can deadlock with a planning "
        "command that holds the project and waits for that task. Only an operator uses it.")),
    ("delivery_dependency_service.py", "reconcile"): (ITERATION_AFTER_TASK, (
        "The command changed a task whose dependents are in another iteration. The late iteration belongs to them. "
        "Only a usage report could hold it and want the first task, and it does not wait for one while it holds the other.")),
    ("github_webhook_service.py", "process"): (ITERATION_AFTER_TASK, (
        "A merged pull request can name tasks of several iterations, each locked with its own. As above.")),
    ("agent_work_service.py", "_lock_actor_holdings"): (ITERATION_AFTER_TASK, (
        "Draining, disabling or removing an agent releases its work in several iterations. As above.")),
    ("planning_window_reconciliation.py", "reconcile_window"): (PROJECT_AFTER_TASK, (
        "Window reconciliation locks the task and then keeps the project FOR SHARE. It can deadlock with a planning "
        "command that holds the project and waits for the task or its iteration, and with a dispatch, which holds the "
        "task tables against writers. Only a PM agent's request cannot: its sign-in takes the planning lock first.")),
    ("team_cleanup.py", "apply_team_cleanup"): (ITERATION_AFTER_TASK, (
        "Team cleanup releases the work of an agent and then takes the agent out of its other iterations. A late usage "
        "report of that agent for a task in one of them holds the iteration and waits for the agent, so they can deadlock.")),
    ("profile_merge_service.py", "merge"): (TASK_AFTER_HOLDER, (
        "Merging a profile writes the tasks that the profile owns after it locked the agents of that profile. A usage report "
        "of such an agent holds the task and waits for the agent. Only a task without an iteration is reached like that, "
        "and the API refuses the profile of an agent as the owner of a task.")),
}


@dataclass(frozen=True)
class Finding:
    rule: str
    row: str
    route: str
    statement: str
    place: str
    earlier: str
    database: str

    def __str__(self) -> str:
        return (f"{self.route} ({self.database}): {self.rule}. Wrong row: {self.row}.\n"
                f"  {self.statement} at {self.place}" + (f"\n  after {self.earlier}" if self.earlier else ""))


# The ASGI scope of the HTTP request that is running. Tasks and threads that a request starts inherit it.
_request: ContextVar[dict[str, Any] | None] = ContextVar("lock_order_request", default=None)
_foreign_keys: dict[str, dict[str, str]] = {}
_findings: list[Finding] = []


def _names(table: str) -> dict[str, str]:
    """The columns of a table that name one of the watched rows."""
    if table not in _foreign_keys:
        mapped = Base.metadata.tables.get(table)
        _foreign_keys[table] = {} if mapped is None else {
            column.key: key.column.table.name for column in mapped.columns for key in column.foreign_keys
            if key.column.table.name in ROWS}
    return _foreign_keys[table]


def _frames() -> list[Any]:
    """The application's calls that lead to the statement, the outermost first, up to the web framework that made them."""
    frames, current, frame = [], greenlet.getcurrent(), sys._getframe(1)
    while True:
        while frame is not None and not frame.f_code.co_filename.startswith(FRAMEWORK):
            if frame.f_code.co_filename.startswith(APPLICATION):
                frames.append(frame)
            frame = frame.f_back
        # The driver runs in a greenlet; the coroutines that wait for it are on the stack of its parent.
        current = current.parent
        if frame is not None or current is None:
            return frames[::-1]
        frame = current.gr_frame


def _signs_in(frames: list[Any]) -> bool:
    return bool(frames) and (Path(frames[0].f_code.co_filename).name, frames[0].f_code.co_name) == SIGN_IN


def _counted(frames: list[Any]) -> list[Any] | None:
    """The calls that a lock is judged by, or None when it is not counted."""
    if _signs_in(frames):
        return None
    for position, frame in enumerate(frames):
        if frame.f_code.co_filename.startswith(ENTRIES):
            return frames[position:]
    # No route or tool is running: a request still counts, and what a test does by itself does not.
    return None if _request.get() is None else frames


def _location(file: str, line: int, name: str) -> str:
    return f"{'app/' + file.removeprefix(APPLICATION) if file.startswith(APPLICATION) else Path(file).name}:{line} {name}"


def _place(frame: Any) -> str:
    return _location(frame.f_code.co_filename, frame.f_lineno, frame.f_code.co_name)


def _route(frames: list[Any]) -> str:
    """The method and path of the request and the route function that it calls, or the tool."""
    request = _request.get()
    called = _place(frames[0]) if frames and frames[0].f_code.co_filename.startswith(ENTRIES) else None
    if called and (request is None or not called.startswith("app/routers/")):
        return called
    # A route knows its path without the prefix that it was included with.
    path, template = request["path"], getattr(request.get("route"), "path", "")
    if template:
        prefix = path.split("/")[:path.count("/") - template.count("/") + 1]
        path = "/".join(prefix) + template
    code = getattr(inspect.unwrap(request["endpoint"]), "__code__", None) if request.get("endpoint") else None
    if called is None and code is not None:
        called = _location(code.co_filename, code.co_firstlineno, code.co_name)
    return f"{request['method']} {path}" + (f" in {called}" if called else "")


def _row_ids(table: str, context: Any) -> set[int | None]:
    """The ids that the statement asks for; None stands for rows that it selects in another way."""
    parameter = re.compile(rf"(id|pk|{table}_id)(_\d+)*$")
    found: set[int] = set()
    for values in context.compiled_parameters or []:
        for name, value in values.items():
            if parameter.match(name):
                found.update(item for item in (value if isinstance(value, (list, tuple, set)) else [value])
                             if isinstance(item, int))
    return set(found) or {None}


def _in_locked_iterations(connection: Any, held: dict[str, dict], tasks: set[int | None]) -> bool:
    """Whether each of these tasks is in an iteration that the request holds ``FOR UPDATE``.

    A statement that names no task ids is taken to mean tasks of such an iteration.
    """
    locked = {key for key, entry in held.get("iterations", {}).items() if entry[0] == UPDATE}
    if not locked or None in tasks:
        return bool(locked)
    # The driver's own cursor: the statement is on this connection and no listener of a test counts it.
    cursor = connection.connection.cursor()
    try:
        cursor.execute(f"SELECT iteration_id FROM tasks WHERE id IN ({', '.join(str(int(key)) for key in tasks)})")
        return {row[0] for row in cursor.fetchall()} <= locked
    finally:
        cursor.close()


def _late_task(connection: Any, held: dict[str, dict], ids: set[int | None]) -> tuple[str, str, dict] | None:
    """Rules 6 and 7 for a lock of these tasks that is ``FOR SHARE`` or stronger."""
    writing = {key for key, entry in held.get("tasks", {}).items() if entry[0] >= NO_KEY_UPDATE}
    late = {key for key in ids if key is None or key not in writing}
    if not late:
        return None
    planning = "planning_state" in held
    holders = {(table, key): entry for table, least in (
        ("agent_actors", NO_KEY_UPDATE), ("agent_task_assignments", SHARE), ("agent_runs", SHARE))
        for key, entry in held.get(table, {}).items() if entry[0] >= least}
    if holders:
        excused = planning and _in_locked_iterations(connection, held, late)
        return None if excused else (TASK_AFTER_HOLDER, "tasks", holders)
    if planning or None in late:
        return None
    higher = {key: held["tasks"][key] for key in writing if key is not None and key > min(late)}
    return (TASK_AFTER_HIGHER_TASK, "tasks", higher) if higher else None


def _note(connection: Any, table: str, ids: set[int | None], strength: int, statement: str, *, insert: bool = False,
          waits: bool = True) -> None:
    frames = _frames()
    here = _place(frames[-1]) if frames else "code outside app/"
    counted = _counted(frames)
    if counted is None:
        if _request.get() is not None and not (_signs_in(frames) and (table, strength) in NOT_COUNTED_AT_SIGN_IN):
            _findings.append(Finding(NOT_COUNTED, table, _route(frames), statement, here, "", connection.dialect.name))
        return
    frames = counted
    ids = ids - connection.info.get("lock_order_created", {}).get(table, set())
    if not ids:
        return
    held = connection.info.setdefault("lock_order", {})
    tasks, planning = held.get("tasks", {}), "planning_state" in held
    have = held.get(table, {})
    # Without ids on both sides a lock counts as new only when no row of the table is held yet.
    new = not have if None in ids or None in have else bool(ids - have.keys())
    wrong = None
    if table == "planning_state" and tasks and not planning:
        wrong = PLANNING_AFTER_TASK, table, tasks
    elif table == "iterations" and tasks and new and (
            not planning or strength >= NO_KEY_UPDATE and max(entry[0] for entry in tasks.values()) > KEY_SHARE):
        wrong = ITERATION_AFTER_TASK, table, tasks
    elif table == "projects" and tasks and new and not planning and not insert:
        wrong = PROJECT_AFTER_TASK, table, tasks
    elif table == "agent_runs" and new:
        whole = {(name, key): entry for name in ("tasks", "agent_actors") for key, entry in held.get(name, {}).items()
                 if entry[0] == UPDATE}
        if whole:
            wrong = RUN_AFTER_UPDATE, table, whole
    if wrong is None and table in {"tasks", "iterations"} and new:
        projects = {key: entry for key, entry in held.get("projects", {}).items() if entry[0] == UPDATE}
        if projects:
            wrong = PROJECT_BEFORE_TASK, "projects", projects
    if wrong is None and table == "tasks" and strength >= SHARE and waits:
        wrong = _late_task(connection, held, ids)
    if wrong is not None and waits:
        rule, row, earlier = wrong
        known = {KNOWN.get((Path(frame.f_code.co_filename).name, frame.f_code.co_name), (None,))[0] for frame in frames}
        if rule not in known:
            _findings.append(Finding(rule, row, _route(frames), statement, here,
                                     " and ".join(sorted({entry[1] for entry in earlier.values()})), connection.dialect.name))
    entries = held.setdefault(table, {})
    for key in ids:
        if key not in entries or entries[key][0] < strength:
            entries[key] = strength, f"{statement} at {here}"


def _before_statement(connection: Any, _cursor: Any, statement: str, _parameters: Any, context: Any, _many: bool) -> None:
    if context is None:
        return
    # The lock of a read comes from the statement object, because SQLite leaves it out of the text.
    clause = getattr(getattr(context, "compiled", None), "statement", None)
    if isinstance(clause, RollbackToSavepointClause):
        _back_to_savepoint(connection, clause.ident)
        return
    if isinstance(clause, SavepointClause):
        _savepoint(connection, clause.ident)
        return
    lock = getattr(clause, "_for_update_arg", None)
    if lock is not None:
        strength = (KEY_SHARE if lock.key_share else SHARE) if lock.read else NO_KEY_UPDATE if lock.key_share else UPDATE
        text = STRENGTHS[strength] + (" NOWAIT" if lock.nowait else "")
        tables = set()
        for source in lock.of or clause.get_final_froms():
            source = getattr(source, "table", source)
            tables |= {getattr(part, "name", None) for part in getattr(source, "_from_objects", [source])}
        for table in ROWS:
            if table in tables:
                _note(connection, table, _row_ids(table, context), strength, f"SELECT {table} {text}", waits=not lock.nowait)
        return
    match = WRITE.match(statement)
    if match is None:
        return
    verb, table = match[1].split()[0], match[2]
    if table == "planning_state":
        _note(connection, table, {1}, NO_KEY_UPDATE, f"{verb} planning_state")
    elif verb == "INSERT":
        named: dict[str, set[int | None]] = {}
        for values in context.compiled_parameters or []:
            for column, target in _names(table).items():
                if values.get(column) is not None:
                    named.setdefault(target, set()).add(values[column])
        for target in ROWS:
            if target in named:
                _note(connection, target, named[target], KEY_SHARE, f"INSERT INTO {table}", insert=True)
    elif table in ROWS and not (connection.dialect.name == "sqlite" and SQLITE_WRITER_SLOT.match(statement)):
        _note(connection, table, _row_ids(table, context), UPDATE if verb == "DELETE" else NO_KEY_UPDATE, f"{verb} {table}")


def _after_insert(_mapper: Any, connection: Any, row: Any) -> None:
    if row.__tablename__ in ROWS:
        connection.info.setdefault("lock_order_created", {}).setdefault(row.__tablename__, set()).add(row.id)


def _end(connection: Any) -> None:
    if connection.invalidated:
        # The server connection is gone, and what was noted for it goes with it.
        return
    connection.info.pop("lock_order", None)
    connection.info.pop("lock_order_created", None)
    connection.info.pop("lock_order_savepoints", None)


def _copy(held: dict[str, dict]) -> dict[str, dict]:
    return {table: dict(rows) for table, rows in held.items()}


def _savepoint(connection: Any, name: str) -> None:
    connection.info.setdefault("lock_order_savepoints", {})[name] = _copy(connection.info.get("lock_order", {}))


def _back_to_savepoint(connection: Any, name: str) -> None:
    """PostgreSQL gives back the rows that were locked since, and keeps the earlier ones."""
    connection.info["lock_order"] = _copy(connection.info["lock_order_savepoints"][name])


def _watch_requests() -> None:
    serve = Starlette.__call__

    @wraps(serve)
    async def remember(self: Starlette, scope: dict[str, Any], receive: Any, send: Any) -> None:
        token = _request.set(scope if scope["type"] == "http" else None)
        try:
            await serve(self, scope, receive, send)
        finally:
            _request.reset(token)

    Starlette.__call__ = remember


def install() -> None:
    """Watch every engine and every web application of this process."""
    _watch_requests()
    event.listen(Engine, "before_cursor_execute", _before_statement)
    event.listen(Mapper, "after_insert", _after_insert)
    event.listen(Engine, "commit", _end)
    event.listen(Engine, "rollback", _end)


def take_findings() -> list[Finding]:
    """The findings since the last call, each once."""
    found = list(dict.fromkeys(_findings))
    _findings.clear()
    return found


@contextmanager
def expected_findings() -> Iterator[list[Finding]]:
    """Collect the findings of a block instead of failing the test by them."""
    before = list(_findings)
    _findings.clear()
    collected: list[Finding] = []
    try:
        yield collected
    finally:
        collected.extend(take_findings())
        _findings.extend(before)
