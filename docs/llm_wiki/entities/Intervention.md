# Intervention

**Location:** `backend/app/cli/iteration_supervisor.py:89`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

## Description

_Auto-generated from `Intervention` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str, fence_state: str)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Intervention (backend/app/cli/iteration_supervisor.py)"]
    n1["Hold"]
    n2["_check_expiry (backend/app/cli/iteration_supervisor.py)"]
    n3["_live_fence (backend/app/cli/iteration_supervisor.py)"]
    n4["_renew (backend/app/cli/iteration_supervisor.py)"]
    n5["_require_dispatch_window (backend/app/cli/iteration_supervisor.py)"]
    n6["_require_renewal_authority (backend/app/cli/iteration_supervisor.py)"]
    n7["_worker (backend/app/cli/iteration_supervisor.py)"]
    n8["_worker_observation (backend/app/cli/iteration_supervisor.py)"]
    n9["_worker_rows (backend/app/cli/iteration_supervisor.py)"]
    n10["execute (backend/app/cli/iteration_supervisor.py)"]
    n11["Journal.require_live_version (backend/app/cli/iteration_supervisor.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
    click n3 "../modules/iteration_supervisor.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/iteration_supervisor.md"
    click n7 "../modules/iteration_supervisor.md"
    click n8 "../modules/iteration_supervisor.md"
    click n9 "../modules/iteration_supervisor.md"
    click n10 "../modules/iteration_supervisor.md"
    click n11 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_expiry` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_live_fence` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 7 |
| `_renew` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 3 |
| `_require_dispatch_window` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `_require_renewal_authority` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_worker` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_worker_observation` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `_worker_rows` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `execute` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `Journal.require_live_version` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
