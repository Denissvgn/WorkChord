# lock_races Module

**Path:** `backend/tests/support/lock_races.py`

## Description

Let two real requests meet at a chosen row lock.

The order never comes from speed. The first request stops inside its open transaction, right after the statement
that locked a row, until the second one waits for a lock in PostgreSQL or has answered. On SQLite, which has one
writer, it stops after its first write until the second request attempts one. Every case runs on its own copy of
one prepared database, so the results of a race can be compared with those of the two requests one after the
other.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `asyncio` | `asyncio` |
| `collections.abc` | `AsyncIterator`, `Awaitable`, `Callable` |
| `contextlib` | `asynccontextmanager` |
| `contextvars` | `ContextVar` |
| `pathlib` | `Path` |
| `psycopg` | `psycopg` |
| `re` | `re` |
| `shutil` | `shutil` |
| `sqlalchemy` | `event`, `text` |
| `sqlalchemy.engine` | `make_url` |
| `sqlalchemy.ext.asyncio` | `create_async_engine` |
| `sqlalchemy.util` | `await_only` |
| `tests.support.database` | `server_sqlite_connect_args` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/database.py"]
    n1["backend/tests/support/lock_races.py"]
    n2["backend/tests/test_row_lock_races.py"]
    n1 --> n0
    n2 --> n1
    click n0 "../modules/support_database.md"
    click n1 "../modules/lock_races.md"
    click n2 "../modules/test_row_lock_races.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_row_lock_races](../modules/test_row_lock_races.md) |
| Outbound | [support_database](../modules/support_database.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Races](../entities/Races.md) | 51 | — | Copies of one prepared database, and the ways to send requests to them. |
| [RawTransaction](../entities/RawTransaction.md) | 225 | — | Another command, reduced to the rows that it locks one after the other. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_lock_kind` | `(statement: str) -> str \| None` | — | What a statement locks, as its text shows: a watched table, whole tables, or the rows that an insert names. |
| `answer` | *(async)* `(send: Send) -> Any` | — | The status of an answer, with its reason when it is a refusal, or the error that ended the request. |
| `_connect` | `(url: Any, **options: Any) -> psycopg.Connection` | — | — |
| `waiting` | `(url: Any) -> list[str]` | — | The statements of this database that wait for a lock now. |
| `until_waiting` | *(async)* `(url: Any, number: int = 1) -> list[str]` | — | — |
| `stop_after_a_given_back_round` | *(async)* `(engine: Any, send: Send, meanwhile: Send, second: Send \| None = None, hold: int \| None = None) -> tuple[list[Any], list[str]]` | — | Stop ``send`` once it gave back the rows of a round, let ``meanwhile`` happen, and go on. |
| `prepared` | *(async)* `(request, factory, read_saved) -> AsyncIterator[Races]` | `@asynccontextmanager` | Copies of the database that ``factory`` works on now. Its other sessions must be closed. |
