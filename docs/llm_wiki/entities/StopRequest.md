# StopRequest

**Location:** `scripts/demo/start_demo_workspace.py:149`
**Kind:** Class
**Bases:** —
**Module:** [start_demo_workspace](../modules/start_demo_workspace.md)

## Description

A stop request a signal handler can make: it only assigns a flag, which is safe at any point of the main thread.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `() -> None` | — | — |
| `set` | `() -> None` | — | — |
| `is_set` | `() -> bool` | — | — |
| `wait` | `(seconds: float) -> bool` | — | Sleep in short steps (a signal ends a sleep early) until the request is made or the time is over. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["StopRequest (scripts/demo/start_demo_workspace.py)"]
    n1["main (scripts/demo/start_demo_workspace.py)"]
    n2["monitor (scripts/demo/start_demo_workspace.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/start_demo_workspace.md"
    click n1 "../modules/start_demo_workspace.md"
    click n2 "../modules/start_demo_workspace.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [start_demo_workspace](../modules/start_demo_workspace.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `main` | call | [start_demo_workspace](../modules/start_demo_workspace.md) | 1 |
| `monitor` | type_reference | [start_demo_workspace](../modules/start_demo_workspace.md) | — |
