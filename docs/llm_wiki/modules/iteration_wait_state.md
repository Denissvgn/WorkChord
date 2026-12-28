# iteration_wait_state Module

**Path:** `backend/app/cli/iteration_wait_state.py`

## Description

What one ``wait`` remembers between reads and between calls.

One file holds the last reported value of each watch, how its reads went, and the cooldown of each
service. It holds no amounts, headers, response bodies or credentials.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `Hold`, `load_json`, `write_json_atomic` |
| `app.cli.iteration_throttle` | `ReadThrottle`, `cooldown` |
| `json` | `json` |
| `math` | `math` |
| `pathlib` | `Path` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_throttle.py"]
    n2["backend/app/cli/iteration_wait_state.py"]
    n3["backend/app/cli/iteration_watch.py"]
    n4["backend/tests/test_iteration_wake.py"]
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_throttle.md"
    click n2 "../modules/iteration_wait_state.md"
    click n3 "../modules/iteration_watch.md"
    click n4 "../modules/test_iteration_wake.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_watch](../modules/iteration_watch.md) |
| Inbound | [test_iteration_wake](../modules/test_iteration_wake.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [WaitState](../entities/WaitState.md) | 53 | — | The records of the watches of one call. ``instance`` and ``repository`` are None when no watch needs them. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `service_of` | `(watch: str) -> str \| None` | — | The service that a watch reads, or None for a process or file of this host. |
| `_stored_state` | `(path: Path) -> dict` | — | Read a stored state, and refuse a file that is not one: it is never overwritten. |
| `_older_records` | `(pauses: dict) -> dict` | — | The read counts of a version 1 file, which kept them for each service. |
