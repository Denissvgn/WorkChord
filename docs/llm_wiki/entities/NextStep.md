# NextStep

**Location:** `backend/app/cli/iteration_supervisor.py:79`
**Kind:** Class
**Bases:** —
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `NextStep` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `owner` | `dict` | *required* | — |
| `action` | `str` | *required* | — |
| `blocker` | `str \| None` | `None` | — |
| `if_effect_absent` | `NextStep \| None` | `None` | — |
| `if_effect_present` | `NextStep \| None` | `None` | — |
| `if_action_fails` | `NextStep \| None` | `None` | — |
| `recheck` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NextStep (backend/app/cli/iteration_supervisor.py)"]
    n1["_attachment_step (backend/app/cli/iteration_supervisor.py)"]
    n2["_hold_step (backend/app/cli/iteration_supervisor.py)"]
    n3["_live_step (backend/app/cli/iteration_supervisor.py)"]
    n4["_offline_fenced_step (backend/app/cli/iteration_supervisor.py)"]
    n5["_offline_publication_step (backend/app/cli/iteration_supervisor.py)"]
    n6["_offline_renewal_step (backend/app/cli/iteration_supervisor.py)"]
    n7["_offline_step (backend/app/cli/iteration_supervisor.py)"]
    n8["_recorded_fence_step (backend/app/cli/iteration_supervisor.py)"]
    n9["_recorded_step (backend/app/cli/iteration_supervisor.py)"]
    n10["_retry_read_step (backend/app/cli/iteration_supervisor.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n1 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
    click n3 "../modules/iteration_supervisor.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/iteration_supervisor.md"
    click n7 "../modules/iteration_supervisor.md"
    click n8 "../modules/iteration_supervisor.md"
    click n9 "../modules/iteration_supervisor.md"
    click n10 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 0 | `action`, `blocker`, `if_action_fails`, `if_effect_absent`, `if_effect_present`, `owner`, `recheck` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_attachment_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `_hold_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 6 |
| `_live_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `_offline_fenced_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_offline_publication_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 7 |
| `_offline_renewal_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 5 |
| `_offline_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 11 |
| `_recorded_fence_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_recorded_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 3 |
| `_retry_read_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
