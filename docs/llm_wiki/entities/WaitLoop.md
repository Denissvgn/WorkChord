# _WaitLoop

**Location:** `backend/app/cli/iteration_watch.py:355`
**Kind:** Class
**Bases:** —
**Module:** [iteration_watch](../modules/iteration_watch.md)

## Description

One call: read what is due, end for news or at the timeout, otherwise sleep until something is due.

The timer and the timeout follow the monotonic clock. A cooldown follows the wall clock, because it
outlives the process.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(watches: dict, state: WaitState, clock, sleep, wall)` | — | — |
| `run` | `(timeout: float, interval: float) -> int` | — | — |
| `_read_due` | `(due: set[str]) -> dict` | — | Read the due watches. One that keeps failing comes last: its refusal would hold back the others. |
| `_find_changes` | `(current: dict) -> list[dict]` | — | The changes. Everything else is saved now, a change only after it was printed. |
| `_print_result` | `(events: list[dict], current: dict, waited: int) -> None` | — | — |
| `_due_now` | `() -> set[str]` | — | All watches at the timer and at the end, and those of a service whose cooldown after a refusal has ended. |
| `_sleep_until_due` | `() -> set[str]` | — | Sleep, and look at the processes and files of this host every second. |
| `_differs` | `(name: str) -> bool` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_WaitLoop (backend/app/cli/iteration_watch.py)"]
    n1["wait (backend/app/cli/iteration_watch.py)"]
    n1 --> n0
    click n0 "../modules/iteration_watch.md"
    click n1 "../modules/iteration_watch.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_watch](../modules/iteration_watch.md) | 8 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `wait` | call | [iteration_watch](../modules/iteration_watch.md) | 1 |
