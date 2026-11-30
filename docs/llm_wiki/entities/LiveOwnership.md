# LiveOwnership

**Location:** `backend/app/cli/iteration_supervisor.py:142`
**Kind:** Class
**Bases:** —
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `LiveOwnership` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `fence` | `dict` | *required* | — |
| `version` | `int` | *required* | — |
| `deadline` | `LeaseDeadline` | *required* | — |
| `task_basis` | `dict` | *required* | — |
| `reviewer_profile` | `int \| None` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LiveOwnership (backend/app/cli/iteration_supervisor.py)"]
    n1["_live_fence (backend/app/cli/iteration_supervisor.py)"]
    n1 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n1 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 0 | `deadline`, `fence`, `reviewer_profile`, `task_basis`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_live_fence` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
