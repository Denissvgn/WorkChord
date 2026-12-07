# GanttTask

**Location:** `backend/app/schemas/gantt.py:33`
**Kind:** Pydantic model
**Bases:** `TaskMetricSignals`
**Module:** [schemas_gantt](../modules/schemas_gantt.md)

## Description

Task representation for Gantt chart.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `title` | `str` | `title` | Yes | No | — | — | — | — |
| `project_id` | `Optional[int]` | `project_id` | No | Yes | `None` | — | — | — |
| `milestone_id` | `Optional[int]` | `milestone_id` | No | Yes | `None` | — | — | — |
| `start_date` | `Optional[date]` | `start_date` | Yes | Yes | — | — | — | — |
| `end_date` | `Optional[date]` | `end_date` | Yes | Yes | — | — | — | — |
| `actual_start_date` | `Optional[date]` | `actual_start_date` | No | Yes | `None` | — | — | — |
| `actual_end_date` | `Optional[date]` | `actual_end_date` | No | Yes | `None` | — | — | — |
| `min_start_date` | `Optional[date]` | `min_start_date` | No | Yes | `None` | — | — | — |
| `max_end_date` | `Optional[date]` | `max_end_date` | No | Yes | `None` | — | — | — |
| `status` | `Optional[str]` | `status` | No | Yes | `None` | — | — | — |
| `displayed_state` | `Optional[str]` | `displayed_state` | No | Yes | `None` | — | — | — |
| `milestone` | `Optional[GanttMilestone]` | `milestone` | No | Yes | `None` | — | — | — |
| `assignee` | `Optional[GanttAssignee]` | `assignee` | No | Yes | `None` | — | — | — |
| `assignees` | `list[GanttAssignee]` | `assignees` | No | No | `[]` | — | — | — |
| `priority` | `int` | `priority` | Yes | No | — | — | — | — |
| `progress` | `float` | `progress` | No | No | `0.0` | — | — | — |
| `effort_days` | `Optional[float]` | `effort_days` | Yes | Yes | — | — | — | — |
| `calculated_effort_days` | `Optional[float]` | `calculated_effort_days` | No | Yes | `None` | — | — | — |
| `effort_hours` | `Optional[float]` | `effort_hours` | Yes | Yes | — | — | — | — |
| `version` | `int` | `version` | No | No | `1` | — | — | — |
| `is_overdue` | `bool` | `is_overdue` | No | No | `False` | — | — | — |
| `is_delayed` | `bool` | `is_delayed` | No | No | `False` | — | — | — |
| `tags` | `list[str]` | `tags` | No | No | `[]` | — | — | — |
| `is_composite` | `bool` | `is_composite` | No | No | `False` | — | — | — |
| `is_optional` | `bool` | `is_optional` | No | No | `False` | — | — | — |
| `is_outside_constraints` | `bool` | `is_outside_constraints` | No | No | `False` | — | — | — |
| `has_inverted_dependency` | `bool` | `has_inverted_dependency` | No | No | `False` | — | — | — |
| `accepted_awaiting_merge` | `bool` | `accepted_awaiting_merge` | No | No | `False` | — | — | — |
| `prerequisite_acceptance_flags` | `list[PrerequisiteAcceptanceFlag]` | `prerequisite_acceptance_flags` | No | No | `[]` | — | — | — |
| `children` | `list['GanttTask']` | `children` | No | No | `[]` | — | — | — |
| `dependencies` | `list[int]` | `dependencies` | No | No | `[]` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GanttTask (backend/app/schemas/gantt.py)"]
    n1["TaskMetricSignals (backend/app/schemas/work_metrics.py)"]
    n2["_task_to_gantt (backend/app/routers/gantt.py)"]
    n3["backend/app/schemas/__init__.py"]
    n4["backend/app/services/accepted_prerequisites.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_gantt.md"
    click n1 "../modules/schemas_work_metrics.md"
    click n2 "../modules/routers_gantt.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/accepted_prerequisites.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_gantt](../modules/schemas_gantt.md) | 0 | `accepted_awaiting_merge`, `actual_end_date`, `actual_start_date`, `assignee`, `assignees`, `calculated_effort_days`, `children`, `dependencies`, `displayed_state`, `effort_days`, `effort_hours`, `end_date` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TaskMetricSignals` | [schemas_work_metrics](../modules/schemas_work_metrics.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_task_to_gantt` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |
| `_task_to_gantt` | type_reference | [routers_gantt](../modules/routers_gantt.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `accepted_prerequisites` | import | [accepted_prerequisites](../modules/accepted_prerequisites.md) | — |
