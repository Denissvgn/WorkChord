# IterationClosure

**Location:** `backend/app/schemas/iteration.py:213`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

_Auto-generated from `IterationClosure` in `backend/app/schemas/iteration.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `revision` | `int` | `revision` | Yes | No | — | — | — | — |
| `can_manage` | `bool` | `can_manage` | Yes | No | — | — | — | — |
| `blocking_tasks` | `dict[str, int]` | `blocking_tasks` | Yes | No | — | — | — | — |
| `closed_on` | `date \| None` | `closed_on` | Yes | Yes | — | — | — | — |
| `released_hours` | `float \| None` | `released_hours` | Yes | Yes | — | — | — | — |
| `released_hours_by_row` | `list[ReleasedHoursRow]` | `released_hours_by_row` | No | No | factory: `list` | — | — | For a closed iteration, released hours per capacity row, computed on read from the rows, absences and dated adjustments as they are now. Unchanged inputs add up to released_hours, the value recorded at the close; a later change to them can make the rows differ from it. Empty while open. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationClosure (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["close_iteration (backend/app/routers/iterations.py)"]
    n3["IterationService.close (backend/app/services/iteration_service.py)"]
    n4["IterationService.closure_status (backend/app/services/iteration_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/iterations.md"
    click n3 "../modules/iteration_service.md"
    click n4 "../modules/iteration_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `blocking_tasks`, `can_manage`, `closed_on`, `released_hours`, `released_hours_by_row`, `revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `close_iteration` | type_reference | [iterations](../modules/iterations.md) | — |
| `IterationService.close` | type_reference | [iteration_service](../modules/iteration_service.md) | — |
| `IterationService.closure_status` | call | [iteration_service](../modules/iteration_service.md) | 1 |
| `IterationService.closure_status` | type_reference | [iteration_service](../modules/iteration_service.md) | — |
