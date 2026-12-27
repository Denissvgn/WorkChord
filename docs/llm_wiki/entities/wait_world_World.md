# World

**Location:** `backend/tests/support/wait_world.py:48`
**Kind:** Class
**Bases:** —
**Module:** [wait_world](../modules/wait_world.md)

## Description

Tasks, pull requests and quotas by watch name. ``fail`` maps a watch name to what a read raises at a second.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(folder, monkeypatch)` | — | — |
| `connect` | `(origin)` | — | — |
| `_refuse` | `(what)` | — | Fail, and remember it for the end of the call, in case the command swallows the failure. |
| `clock` | `()` | — | — |
| `wall` | `()` | — | — |
| `at` | `(second, action)` | — | — |
| `sleep` | `(seconds)` | — | — |
| `advance` | `(second)` | — | — |
| `write` | `(name, text = 'x')` | — | — |
| `_read` | `(name)` | — | — |
| `get` | `(origin, path, key, *, header)` | — | — |
| `run` | `(argv, **options)` | — | — |
| `state` | `()` | `@property` | — |
| `stored` | `()` | — | — |
| `call` | `(capsys, *argv, state = None, timeout = 1500, repository = 'example/project')` | — | One call of the command, checked for what no call may do. Its result also says when it started and ended. |
| `seconds` | `(name, start = 0, end = float('inf'))` | — | When a watch was read, in whole seconds. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["World (backend/tests/support/wait_world.py)"]
    n1["world (backend/tests/test_iteration_wake.py)"]
    n2["world (backend/tests/test_iteration_wake_decisions.py)"]
    n3["world (backend/tests/test_iteration_wake_server.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/wait_world.md"
    click n1 "../modules/test_iteration_wake.md"
    click n2 "../modules/test_iteration_wake_decisions.md"
    click n3 "../modules/test_iteration_wake_server.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wait_world](../modules/wait_world.md) | 16 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `world` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `world` | call | [test_iteration_wake_decisions](../modules/test_iteration_wake_decisions.md) | 1 |
| `world` | call | [test_iteration_wake_server](../modules/test_iteration_wake_server.md) | 1 |
