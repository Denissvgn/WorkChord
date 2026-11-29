# Journal

**Location:** `backend/app/cli/iteration_supervisor.py:150`
**Kind:** Class
**Bases:** —
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

## Description

_Auto-generated from `Journal` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(path: Path, record: dict, *, read_only = False)` | — | — |
| `observe_fulfillment` | `(operation, observation)` | — | — |
| `lease_deadline` | `(*, confirmed = False)` | — | — |
| `observe_task_version` | `(task_id, version)` | — | — |
| `require_live_version` | `(version)` | — | — |
| `observe_intervention` | `(exc)` | — | — |
| `save` | `()` | — | — |
| `operation` | `(name: str, intent: dict, *, key: str \| None = None) -> dict` | — | — |
| `interrupted` | `()` | — | — |
| `check_dispatch` | `(name, operation, *, after_restart = False)` | — | — |
| `dispatch` | `(name, operation: dict, action, *, blocker = None, check_fence = None)` | — | — |
| `receipt` | `(name: str, operation: dict, evidence: dict)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Journal (backend/app/cli/iteration_supervisor.py)"]
    n1["_live_step (backend/app/cli/iteration_supervisor.py)"]
    n2["execute (backend/app/cli/iteration_supervisor.py)"]
    n3["status (backend/app/cli/iteration_supervisor.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n1 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
    click n3 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 12 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_live_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `execute` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `status` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
