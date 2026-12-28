# RowDays

**Location:** `backend/app/schemas/gantt.py:178`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_gantt](../modules/schemas_gantt.md)

## Description

One capacity row's work counted in tasks and in whole working days, never converted to or from hours.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `member_id` | `int` | `member_id` | Yes | No | — | — | — | — |
| `task_count` | `int` | `task_count` | Yes | No | — | — | — | — |
| `occupied_days` | `int \| None` | `occupied_days` | Yes | Yes | — | — | — | — |
| `tasks_without_days` | `int \| None` | `tasks_without_days` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RowDays (backend/app/schemas/gantt.py)"]
    n1["BaseModel"]
    n2["SchedulerService._row_days (backend/app/services/scheduler_service.py)"]
    n3["SchedulerService.saved_row_days (backend/app/services/scheduler_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_gantt.md"
    click n2 "../modules/scheduler_service.md"
    click n3 "../modules/scheduler_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_gantt](../modules/schemas_gantt.md) | 0 | `member_id`, `occupied_days`, `task_count`, `tasks_without_days` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SchedulerService._row_days` | call | [scheduler_service](../modules/scheduler_service.md) | 1 |
| `SchedulerService._row_days` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService.saved_row_days` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
