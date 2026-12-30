# lock_order Module

**Path:** `backend/tests/support/lock_order.py`

## Description

Notice a request that locks rows in an order that can deadlock on PostgreSQL.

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

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `app` |
| `app.database` | `Base` |
| `collections.abc` | `Iterator` |
| `contextlib` | `contextmanager` |
| `contextvars` | `ContextVar` |
| `dataclasses` | `dataclass` |
| `fastapi` | `fastapi` |
| `functools` | `wraps` |
| `greenlet` | `greenlet` |
| `inspect` | `inspect` |
| `pathlib` | `Path` |
| `re` | `re` |
| `sqlalchemy` | `event` |
| `sqlalchemy.engine` | `Engine` |
| `sqlalchemy.orm` | `Mapper` |
| `sqlalchemy.sql.elements` | `RollbackToSavepointClause`, `SavepointClause` |
| `starlette` | `starlette` |
| `starlette.applications` | `Starlette` |
| `sys` | `sys` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/tests/conftest.py"]
    n2["backend/tests/support/lock_order.py"]
    n3["backend/tests/test_lock_order.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n3 --> n0
    n3 --> n2
    click n0 "../modules/app_database.md"
    click n1 "../modules/conftest.md"
    click n2 "../modules/lock_order.md"
    click n3 "../modules/test_lock_order.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [conftest](../modules/conftest.md) |
| Inbound | [test_lock_order](../modules/test_lock_order.md) |
| Outbound | [app_database](../modules/app_database.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 2 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Finding](../entities/lock_order_Finding.md) | 155 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_names` | `(table: str) -> dict[str, str]` | — | The columns of a table that name one of the watched rows. |
| `_frames` | `() -> list[Any]` | — | The application's calls that lead to the statement, the outermost first, up to the web framework that made them. |
| `_signs_in` | `(frames: list[Any]) -> bool` | — | — |
| `_counted` | `(frames: list[Any]) -> list[Any] \| None` | — | The calls that a lock is judged by, or None when it is not counted. |
| `_location` | `(file: str, line: int, name: str) -> str` | — | — |
| `_place` | `(frame: Any) -> str` | — | — |
| `_route` | `(frames: list[Any]) -> str` | — | The method and path of the request and the route function that it calls, or the tool. |
| `_row_ids` | `(table: str, context: Any) -> set[int \| None]` | — | The ids that the statement asks for; None stands for rows that it selects in another way. |
| `_in_locked_iterations` | `(connection: Any, held: dict[str, dict], tasks: set[int \| None]) -> bool` | — | Whether each of these tasks is in an iteration that the request holds ``FOR UPDATE``. |
| `_late_task` | `(connection: Any, held: dict[str, dict], ids: set[int \| None]) -> tuple[str, str, dict] \| None` | — | Rules 6 and 7 for a lock of these tasks that is ``FOR SHARE`` or stronger. |
| `_note` | `(connection: Any, table: str, ids: set[int \| None], strength: int, statement: str, *, insert: bool = False, waits: bool = True) -> None` | — | — |
| `_before_statement` | `(connection: Any, _cursor: Any, statement: str, _parameters: Any, context: Any, _many: bool) -> None` | — | — |
| `_after_insert` | `(_mapper: Any, connection: Any, row: Any) -> None` | — | — |
| `_end` | `(connection: Any) -> None` | — | — |
| `_copy` | `(held: dict[str, dict]) -> dict[str, dict]` | — | — |
| `_savepoint` | `(connection: Any, name: str) -> None` | — | — |
| `_back_to_savepoint` | `(connection: Any, name: str) -> None` | — | PostgreSQL gives back the rows that were locked since, and keeps the earlier ones. |
| `_watch_requests` | `() -> None` | — | — |
| `install` | `() -> None` | — | Watch every engine and every web application of this process. |
| `take_findings` | `() -> list[Finding]` | — | The findings since the last call, each once. |
| `expected_findings` | `() -> Iterator[list[Finding]]` | `@contextmanager` | Collect the findings of a block instead of failing the test by them. |
