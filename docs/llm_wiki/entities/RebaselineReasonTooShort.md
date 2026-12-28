# RebaselineReasonTooShort

**Location:** `backend/app/services/scheduler_service.py:46`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [scheduler_service](../modules/scheduler_service.md)

## Description

A rebaseline was asked for without saying why.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RebaselineReasonTooShort (backend/app/services/scheduler_service.py)"]
    n1["ValueError"]
    n2["backend/app/routers/gantt.py"]
    n3["SchedulerService.schedule_iteration (backend/app/services/scheduler_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/scheduler_service.md"
    click n2 "../modules/routers_gantt.md"
    click n3 "../modules/scheduler_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [scheduler_service](../modules/scheduler_service.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `gantt` | import | [routers_gantt](../modules/routers_gantt.md) | — |
| `SchedulerService.schedule_iteration` | call | [scheduler_service](../modules/scheduler_service.md) | 1 |
