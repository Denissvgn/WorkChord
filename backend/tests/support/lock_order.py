"""Notice a request that locks rows in an order that can deadlock on PostgreSQL.

``conftest.py`` switches this on for every test. It reads the statements of each request's transaction, on
SQLite and PostgreSQL, so no race is needed and any test that calls a route checks that route. A row counts as
locked by ``UPDATE`` and ``DELETE``, by a read ``FOR UPDATE`` or ``FOR SHARE``, and by an insert that names it
in a foreign key, which PostgreSQL turns into ``FOR KEY SHARE``. The rules, from
``docs/database-runtime-policy.md``:

1. The shared planning row is never asked for after a task.
2. An iteration is not locked after a task. Under the planning lock this means a lock that excludes others, of
   an iteration that was not held before; without the planning lock also an insert that names one.
3. A project that is locked ``FOR UPDATE`` is not followed by a task or an iteration that was not held. This is
   what allows every command to name its project last.
4. Without the planning lock a project is not locked by a read after a task.
5. A task or an agent that is locked ``FOR UPDATE`` or deleted is not followed by a lock of a run that was not
   held: a read, a write, or an insert that names one. A run event holds its run and then names the task and the
   agent, and it never takes the planning lock, so this counts under the planning lock too.

A lock ``NOWAIT`` cannot wait, so it never breaks a rule as the late one. The row counts as held afterwards: a later
lock that waits is judged by it.

A place that breaks a rule for a known reason stands in ``KNOWN``. A second wrong order of the same rule inside a
listed function passes unnoticed, and so does a listed function that has stopped breaking its rule.

Over REST only locks that a request takes from its route function on are counted. The sign-in of a PM agent takes
the planning lock before that, but the same route called by a person does not have it, so a route must be in order
without it. Over MCP that sign-in is counted, so there the check lets a PM agent's request pass where rules 2 and 4
would find the same command of another caller.

What it cannot see: a route that no test calls; a service that a test calls directly, because the test's own
session can carry changes from before the call; locks by triggers and cascades; table locks; a lock written as
SQL text; two tasks in the wrong order; the order of agents and runs beyond rule 5. On SQLite a write that changes nothing takes the
writer slot of the database and is not counted as a row lock. A row that the transaction itself created is not
counted either, because nobody else can hold it.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import re
import sys
from typing import Any

import greenlet
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Mapper
from sqlalchemy.sql.elements import RollbackToSavepointClause, SavepointClause

import app
from app.database import Base

APPLICATION = str(Path(app.__file__).parent) + "/"
ROWS = ("planning_state", "projects", "iterations", "tasks", "agent_actors", "agent_runs")
KEY_SHARE, SHARE, NO_KEY_UPDATE, UPDATE = range(1, 5)
STRENGTHS = {KEY_SHARE: "FOR KEY SHARE", SHARE: "FOR SHARE", NO_KEY_UPDATE: "FOR NO KEY UPDATE", UPDATE: "FOR UPDATE"}
WRITE = re.compile(r"\s*(UPDATE|DELETE FROM|INSERT INTO|INSERT OR IGNORE INTO)\s+(?:\w+\.)?(\w+)")
SQLITE_WRITER_SLOT = re.compile(r"\s*UPDATE (tasks|projects|agent_actors|agent_runs) SET id ?= ?(?:\1\.)?id\b")

PLANNING_AFTER_TASK = "planning after task"
ITERATION_AFTER_TASK = "iteration after task"
PROJECT_BEFORE_TASK = "project FOR UPDATE before task"
PROJECT_AFTER_TASK = "project after task"
RUN_AFTER_UPDATE = "run after task or agent FOR UPDATE"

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
                f"  {self.statement} at {self.place}\n  after {self.earlier}")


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


def _request_frames() -> list[Any] | None:
    """The application's calls from the route inwards, or None outside a request."""
    frames, current, frame = [], greenlet.getcurrent(), sys._getframe(1)
    while True:
        while frame is not None:
            if frame.f_code.co_filename.startswith(APPLICATION):
                frames.append(frame)
            frame = frame.f_back
        # The driver runs in a greenlet; the coroutines that wait for it are on the stack of its parent.
        current = current.parent
        if current is None:
            break
        frame = current.gr_frame
    frames.reverse()
    for position, frame in enumerate(frames):
        if frame.f_code.co_filename.startswith((APPLICATION + "routers/", APPLICATION + "mcp")):
            return frames[position:]
    return None


def _place(frame: Any) -> str:
    return f"app/{frame.f_code.co_filename.removeprefix(APPLICATION)}:{frame.f_lineno} {frame.f_code.co_name}"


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


def _note(connection: Any, table: str, ids: set[int | None], strength: int, statement: str, *, insert: bool = False,
          waits: bool = True) -> None:
    frames = _request_frames()
    if frames is None:
        return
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
    here = _place(frames[-1])
    if wrong is not None and waits:
        rule, row, earlier = wrong
        known = {KNOWN.get((Path(frame.f_code.co_filename).name, frame.f_code.co_name), (None,))[0] for frame in frames}
        if rule not in known:
            _findings.append(Finding(rule, row, _place(frames[0]), statement, here,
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


def install() -> None:
    """Watch every engine of this process."""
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
