# WaitState

**Location:** `backend/app/cli/iteration_wait_state.py:53`
**Kind:** Class
**Bases:** —
**Module:** [iteration_wait_state](../modules/iteration_wait_state.md)

## Description

The records of the watches of one call. ``instance`` and ``repository`` are None when no watch needs them.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(path: Path, watches: list[str], *, instance: str \| None, repository: str \| None)` | — | — |
| `may_begin_unread` | `(now: float) -> bool` | — | Whether a call goes on that can read nothing at its start. |
| `has_refusal` | `() -> bool` | — | — |
| `failed_reads` | `(watch: str) -> int` | — | — |
| `resting` | `(watch: str, now: float) -> bool` | — | Whether the watch must not be read now: it is stopped, or its service is in a cooldown. |
| `succeeded` | `(watch: str, now: float) -> None` | — | — |
| `failed` | `(watch: str, error: Exception, now: float) -> None` | — | Count a failed read. Only a refusal can stop the watch, and only from the fourth failure in a row on. |
| `retry` | `(watch: str) -> None` | — | Give one watch its reads back. A cooldown of its service stays. |
| `_times` | `(watch: str, *names: str) -> dict` | — | — |
| `resumes` | `() -> dict[str, float]` | — | When the cooldown after a refusal ends, for each service that has a watch to read then. |
| `drop_ended_pauses` | `(services: set, now: float) -> None` | — | Forget the cooldowns that had ended when these services were read. |
| `_stopped` | `(service: str) -> bool` | — | — |
| `schedule` | `(tick: float) -> None` | — | Note when each watch is read next, for whoever reads the file. |
| `paused` | `() -> dict` | — | The cooldowns of the services that this call watches. One of another service only stays in the file. |
| `_trouble` | `() -> dict[str, str]` | — | The watches that have used up their reads, each with what that means. |
| `owner_is_due` | `() -> bool` | — | Whether the owner has not been told yet what is wrong with a watch. |
| `needs_owner` | `() -> list[dict]` | — | — |
| `reported` | `(values: dict, now: float) -> None` | — | Take over what was just printed. A wait that ends before this reports the same again. |
| `save` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WaitState (backend/app/cli/iteration_wait_state.py)"]
    n1["_WaitLoop.__init__ (backend/app/cli/iteration_watch.py)"]
    n2["wait (backend/app/cli/iteration_watch.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_wait_state.md"
    click n1 "../modules/iteration_watch.md"
    click n2 "../modules/iteration_watch.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_wait_state](../modules/iteration_wait_state.md) | 19 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_WaitLoop.__init__` | type_reference | [iteration_watch](../modules/iteration_watch.md) | — |
| `wait` | call | [iteration_watch](../modules/iteration_watch.md) | 1 |
