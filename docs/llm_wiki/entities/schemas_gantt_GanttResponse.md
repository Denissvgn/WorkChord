# GanttResponse

**Location:** `backend/app/schemas/gantt.py:228`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_gantt](../modules/schemas_gantt.md)

## Description

Full Gantt chart response.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `iteration` | `IterationResponse` | `iteration` | Yes | No | — | — | — | — |
| `tasks` | `list[GanttTask]` | `tasks` | Yes | No | — | — | — | — |
| `overdue_task_ids` | `list[int]` | `overdue_task_ids` | No | No | `[]` | — | — | — |
| `inverted_dependencies` | `list[InvertedDependency]` | `inverted_dependencies` | No | No | `[]` | — | — | — |
| `holidays` | `list[date]` | `holidays` | No | No | `[]` | — | — | — |
| `weekends` | `list[date]` | `weekends` | No | No | `[]` | — | — | — |
| `member_vacations` | `dict[int, list[date]]` | `member_vacations` | No | No | `{}` | — | — | — |
| `row_days` | `list[RowDays]` | `row_days` | No | No | factory: `list` | — | — | — |
| `schedule_result` | `Optional[ScheduleResult]` | `schedule_result` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GanttResponse (backend/app/schemas/gantt.py)"]
    n1["BaseModel"]
    n2["get_gantt_data (backend/app/routers/gantt.py)"]
    n3["backend/app/schemas/__init__.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_gantt.md"
    click n2 "../modules/routers_gantt.md"
    click n3 "../modules/schemas___init__.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_gantt](../modules/schemas_gantt.md) | 0 | `holidays`, `inverted_dependencies`, `iteration`, `member_vacations`, `overdue_task_ids`, `row_days`, `schedule_result`, `tasks`, `weekends` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_gantt_data` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |
| `get_gantt_data` | type_reference | [routers_gantt](../modules/routers_gantt.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
