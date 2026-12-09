# IterationResponse

**Location:** `backend/app/schemas/iteration.py:97`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

_Auto-generated from `IterationResponse` in `backend/app/schemas/iteration.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | config_class |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `nominal_day_hours` | `float` | `nominal_day_hours` | No | No | `8` | — | — | — |
| `revision` | `int` | `revision` | No | No | `1` | — | — | — |
| `closed_on` | `date \| None` | `closed_on` | No | Yes | `None` | — | — | — |
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `calendar_id` | `int` | `calendar_id` | Yes | No | — | — | — | — |
| `additional_calendar_ids` | `list[int]` | `additional_calendar_ids` | No | No | factory: `list` | — | — | — |
| `missing_calendar_years` | `list[int]` | `missing_calendar_years` | No | No | factory: `list` | — | — | — |
| `project_id` | `Optional[int]` | `project_id` | No | Yes | `None` | — | — | — |
| `project` | `Optional[IterationProjectSummary]` | `project` | No | Yes | `None` | — | — | — |
| `start_date` | `date` | `start_date` | Yes | No | — | — | — | — |
| `end_date` | `date` | `end_date` | Yes | No | — | — | — | — |
| `manager_email` | `Optional[str]` | `manager_email` | No | Yes | `None` | — | — | — |
| `require_merged_prerequisites` | `bool` | `require_merged_prerequisites` | No | No | `False` | — | — | — |
| `prerequisite_repository` | `Optional[str]` | `prerequisite_repository` | No | Yes | `None` | — | — | — |
| `prerequisite_branch` | `Optional[str]` | `prerequisite_branch` | No | Yes | `None` | — | — | — |
| `working_days` | `int` | `working_days` | No | No | `0` | — | — | — |
| `released_hours` | `float \| None` | `released_hours` | No | Yes | `None` | — | — | Released hours recorded when the iteration closed, the same value the closure read reports. Null while the iteration is open; null on a closed iteration means the value is unknown, never 0. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationResponse (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["get_gantt_data (backend/app/routers/gantt.py)"]
    n3["create_iteration (backend/app/routers/iterations.py)"]
    n4["get_iteration (backend/app/routers/iterations.py)"]
    n5["get_iterations (backend/app/routers/iterations.py)"]
    n6["update_iteration (backend/app/routers/iterations.py)"]
    n7["list_project_iterations (backend/app/routers/projects.py)"]
    n8["backend/app/schemas/__init__.py"]
    n9["backend/app/schemas/gantt.py"]
    n10["IterationService.to_response (backend/app/services/iteration_service.py)"]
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
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/routers_gantt.md"
    click n3 "../modules/iterations.md"
    click n4 "../modules/iterations.md"
    click n5 "../modules/iterations.md"
    click n6 "../modules/iterations.md"
    click n7 "../modules/projects.md"
    click n8 "../modules/schemas___init__.md"
    click n9 "../modules/schemas_gantt.md"
    click n10 "../modules/iteration_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `additional_calendar_ids`, `calendar_id`, `closed_on`, `end_date`, `id`, `manager_email`, `missing_calendar_years`, `name`, `nominal_day_hours`, `prerequisite_branch`, `prerequisite_repository`, `project` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_gantt_data` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |
| `create_iteration` | type_reference | [iterations](../modules/iterations.md) | — |
| `get_iteration` | type_reference | [iterations](../modules/iterations.md) | — |
| `get_iterations` | type_reference | [iterations](../modules/iterations.md) | — |
| `update_iteration` | type_reference | [iterations](../modules/iterations.md) | — |
| `list_project_iterations` | type_reference | [projects](../modules/projects.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `gantt` | import | [schemas_gantt](../modules/schemas_gantt.md) | — |
| `IterationService.to_response` | call | [iteration_service](../modules/iteration_service.md) | 1 |
| `IterationService.to_response` | type_reference | [iteration_service](../modules/iteration_service.md) | — |
