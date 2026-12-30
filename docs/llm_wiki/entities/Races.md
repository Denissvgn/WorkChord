# Races

**Location:** `backend/tests/support/lock_races.py:51`
**Kind:** Class
**Bases:** —
**Module:** [lock_races](../modules/lock_races.md)

## Description

Copies of one prepared database, and the ways to send requests to them.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(factory, copy: Callable[[], Any], drop: Callable[[Any], None], read_saved)` | — | — |
| `database` | *(async)* `() -> AsyncIterator[Any]` | `@asynccontextmanager` | One case: every session of the application works on a fresh copy. |
| `saved` | *(async)* `() -> dict[str, Any]` | — | What the requests left: the task, and how many rows of each kind. |
| `one_after_the_other` | *(async)* `(first: Send, second: Send) -> tuple[Any, Any, dict[str, Any]]` | — | — |
| `holds` | *(async)* `(send: Send) -> list[int]` | — | The statements of a request, by number, after which it holds a lock of another kind. |
| `race` | *(async)* `(first: Send, second: Send, hold: int) -> tuple[Any, Any, dict[str, Any]]` | — | Send ``first``, stop it after its statement number ``hold``, send ``second``, and let both finish. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Races (backend/tests/support/lock_races.py)"]
    n1["prepared (backend/tests/support/lock_races.py)"]
    n1 --> n0
    click n0 "../modules/lock_races.md"
    click n1 "../modules/lock_races.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [lock_races](../modules/lock_races.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `prepared` | call | [lock_races](../modules/lock_races.md) | 2 |
| `prepared` | type_reference | [lock_races](../modules/lock_races.md) | — |
