# ReleaseWorkChord

**Location:** `backend/app/cli/iteration_release.py:142`
**Kind:** Class
**Bases:** —
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

The coordinator's operator-scoped WorkChord reads and release writes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(origin: str, key: str, *, transport: httpx.BaseTransport \| None = None)` | — | — |
| `_send` | `(method, path, **kwargs)` | — | — |
| `post` | `(path: str, payload: dict, reason: str)` | — | — |
| `get` | `(path: str, params: dict \| None = None)` | — | — |
| `put` | `(path: str, payload: dict, reason: str)` | — | — |
| `close` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseWorkChord (backend/app/cli/iteration_release.py)"]
    n1["_check_operator (backend/app/cli/iteration_delivery.py)"]
    n2["deliver (backend/app/cli/iteration_delivery.py)"]
    n3["_clients (backend/app/cli/iteration_release.py)"]
    n4["test_the_release_client_sends_an_encoded_latin1_safe_reason (backend/tests/test_command_reason_header.py)"]
    n5["ArgvRelease.release (backend/tests/test_iteration_delivery_argv.py)"]
    n6["World.__init__ (backend/tests/test_iteration_release.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_delivery.md"
    click n2 "../modules/iteration_delivery.md"
    click n3 "../modules/iteration_release.md"
    click n4 "../modules/test_command_reason_header.md"
    click n5 "../modules/test_iteration_delivery_argv.md"
    click n6 "../modules/test_iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_operator` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `deliver` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `_clients` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `test_the_release_client_sends_an_encoded_latin1_safe_reason` | call | [test_command_reason_header](../modules/test_command_reason_header.md) | 1 |
| `ArgvRelease.release` | call | [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) | 1 |
| `World.__init__` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
