# StopRequest

**Location:** `scripts/demo/start_demo_workspace.py:222`
**Kind:** Class
**Bases:** —
**Module:** [start_demo_workspace](../modules/start_demo_workspace.md)

## Description

Defer signals during resource bookkeeping and interrupt blocking startup waits.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `() -> None` | — | — |
| `set` | `() -> None` | — | — |
| `is_set` | `() -> bool` | — | — |
| `check_startup` | `() -> None` | — | — |
| `interruptible_wait` | `() -> Iterator[None]` | `@contextmanager` | — |
| `wait` | `(seconds: float) -> bool` | — | Check for a stop request between short sleeps while waiting for the deadline. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["StopRequest (scripts/demo/start_demo_workspace.py)"]
    n1["issue_local_admin_code (scripts/demo/start_demo_workspace.py)"]
    n2["launch_demo (scripts/demo/start_demo_workspace.py)"]
    n3["monitor (scripts/demo/start_demo_workspace.py)"]
    n4["run_setup (scripts/demo/start_demo_workspace.py)"]
    n5["run_startup_command (scripts/demo/start_demo_workspace.py)"]
    n6["wait_ready (scripts/demo/start_demo_workspace.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/start_demo_workspace.md"
    click n1 "../modules/start_demo_workspace.md"
    click n2 "../modules/start_demo_workspace.md"
    click n3 "../modules/start_demo_workspace.md"
    click n4 "../modules/start_demo_workspace.md"
    click n5 "../modules/start_demo_workspace.md"
    click n6 "../modules/start_demo_workspace.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [start_demo_workspace](../modules/start_demo_workspace.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `issue_local_admin_code` | call | [start_demo_workspace](../modules/start_demo_workspace.md) | 1 |
| `issue_local_admin_code` | type_reference | [start_demo_workspace](../modules/start_demo_workspace.md) | — |
| `launch_demo` | call | [start_demo_workspace](../modules/start_demo_workspace.md) | 1 |
| `monitor` | type_reference | [start_demo_workspace](../modules/start_demo_workspace.md) | — |
| `run_setup` | type_reference | [start_demo_workspace](../modules/start_demo_workspace.md) | — |
| `run_startup_command` | type_reference | [start_demo_workspace](../modules/start_demo_workspace.md) | — |
| `wait_ready` | type_reference | [start_demo_workspace](../modules/start_demo_workspace.md) | — |
