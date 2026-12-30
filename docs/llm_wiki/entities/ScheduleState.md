# ScheduleState

**Location:** `backend/app/services/task_status_service.py:693`
**Kind:** Class
**Bases:** —
**Module:** [task_status_service](../modules/task_status_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What the capacity check says about applying an iteration's schedule now, without calculating one.

``read`` is false when the check itself was refused, so nothing is known. ``blockers`` are the findings
that refuse an apply, apart from saved commitments, which a rebaseline may release; ``over_capacity``
says that saved commitments already exceed capacity on some day.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `read` | `bool` | *required* | — |
| `blockers` | `list` | *required* | — |
| `over_capacity` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ScheduleState (backend/app/services/task_status_service.py)"]
    n1["auto_schedule_blockers (backend/app/services/task_status_service.py)"]
    n1 --> n0
    click n0 "../modules/task_status_service.md"
    click n1 "../modules/task_status_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_status_service](../modules/task_status_service.md) | 0 | `blockers`, `over_capacity`, `read` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `auto_schedule_blockers` | call | [task_status_service](../modules/task_status_service.md) | 4 |
| `auto_schedule_blockers` | type_reference | [task_status_service](../modules/task_status_service.md) | — |
