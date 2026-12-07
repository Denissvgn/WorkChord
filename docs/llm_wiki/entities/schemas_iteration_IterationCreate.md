# IterationCreate

**Location:** `backend/app/schemas/iteration.py:19`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

Schema for creating an iteration.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `name` | `str` | `name` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `calendar_id` | `Optional[int]` | `calendar_id` | No | Yes | `None` | — | — | — |
| `additional_calendar_ids` | `list[int]` | `additional_calendar_ids` | No | No | factory: `list` | max_length=100 | — | — |
| `project_id` | `Optional[int]` | `project_id` | No | Yes | `None` | — | — | — |
| `start_date` | `date` | `start_date` | Yes | No | — | — | — | — |
| `end_date` | `date` | `end_date` | Yes | No | — | — | — | — |
| `manager_email` | `Optional[str]` | `manager_email` | No | Yes | `None` | max_length=255 | — | — |
| `require_merged_prerequisites` | `bool` | `require_merged_prerequisites` | No | No | `False` | — | — | — |
| `prerequisite_repository` | `Optional[str]` | `prerequisite_repository` | No | Yes | `None` | max_length=255 | — | — |
| `prerequisite_branch` | `Optional[str]` | `prerequisite_branch` | No | Yes | `None` | max_length=255 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationCreate (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["create_iteration (backend/app/routers/agent_planning.py)"]
    n4["write_new_iteration_import (backend/app/routers/export.py)"]
    n5["create_iteration (backend/app/routers/iterations.py)"]
    n6["preview_prerequisite_policy (backend/app/routers/iterations.py)"]
    n7["backend/app/schemas/__init__.py"]
    n8["AgentPlanningService.create_iteration (backend/app/services/agent_planning_service.py)"]
    n9["IterationService.create (backend/app/services/iteration_service.py)"]
    n10["test_retained_titles_notes_and_corrections_never_attach_to_replacement_scope (backend/tests/test_time_reports.py)"]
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
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent_planning.md"
    click n4 "../modules/export.md"
    click n5 "../modules/iterations.md"
    click n6 "../modules/iterations.md"
    click n7 "../modules/schemas___init__.md"
    click n8 "../modules/agent_planning_service.md"
    click n9 "../modules/iteration_service.md"
    click n10 "../modules/test_time_reports.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `additional_calendar_ids`, `calendar_id`, `end_date`, `manager_email`, `name`, `prerequisite_branch`, `prerequisite_repository`, `project_id`, `require_merged_prerequisites`, `start_date` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `create_iteration` | type_reference | [routers_agent_planning](../modules/routers_agent_planning.md) | — |
| `write_new_iteration_import` | call | [export](../modules/export.md) | 1 |
| `create_iteration` | type_reference | [iterations](../modules/iterations.md) | — |
| `preview_prerequisite_policy` | type_reference | [iterations](../modules/iterations.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `AgentPlanningService.create_iteration` | type_reference | [agent_planning_service](../modules/agent_planning_service.md) | — |
| `IterationService.create` | type_reference | [iteration_service](../modules/iteration_service.md) | — |
| `test_retained_titles_notes_and_corrections_never_attach_to_replacement_scope` | call | [test_time_reports](../modules/test_time_reports.md) | 2 |
