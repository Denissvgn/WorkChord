# AgentPipelinePageQuery

**Location:** `backend/app/schemas/agent.py:622`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Column, scope and filters for a bounded Pipeline read.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_page_scope` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `stage` | `AgentPipelineStage \| None` | `stage` | No | Yes | `None` | — | — | — |
| `limit` | `int` | `limit` | No | No | `30` | ge=1; le=100 | — | — |
| `cursor` | `str \| None` | `cursor` | No | Yes | `None` | max_length=128 | — | — |
| `project_id` | `int \| None` | `project_id` | No | Yes | `None` | gt=0 | — | — |
| `iteration_id` | `int \| None` | `iteration_id` | No | Yes | `None` | gt=0 | — | — |
| `backlog` | `bool` | `backlog` | No | No | `False` | — | — | — |
| `search` | `str` | `search` | No | No | `''` | max_length=1024 | — | — |
| `agent` | `str` | `agent` | No | No | `''` | max_length=255 | — | — |
| `filter_project_id` | `int \| None` | `filter_project_id` | No | Yes | `None` | gt=0 | — | — |
| `assignee_id` | `int \| None` | `assignee_id` | No | Yes | `None` | ge=-1 | — | — |
| `milestone_id` | `int \| None` | `milestone_id` | No | Yes | `None` | gt=0 | — | — |
| `priority` | `int \| None` | `priority` | No | Yes | `None` | — | — | — |
| `status` | `str \| None` | `status` | No | Yes | `None` | max_length=30 | — | — |
| `has_dependency` | `bool \| None` | `has_dependency` | No | Yes | `None` | — | — | — |
| `is_overdue` | `bool \| None` | `is_overdue` | No | Yes | `None` | — | — | — |
| `is_iteration_overflow` | `bool \| None` | `is_iteration_overflow` | No | Yes | `None` | — | — | — |
| `is_blocked` | `bool \| None` | `is_blocked` | No | Yes | `None` | — | — | — |
| `agent_ready` | `bool \| None` | `agent_ready` | No | Yes | `None` | — | — | — |
| `needs_attention` | `bool \| None` | `needs_attention` | No | Yes | `None` | — | — | — |
| `planning_issue` | `Literal['unassigned', 'missing-effort', 'any', 'unscheduled', 'at-risk', 'agent-definition'] \| None` | `planning_issue` | No | Yes | `None` | — | — | — |
| `start_date_from` | `date \| None` | `start_date_from` | No | Yes | `None` | — | — | — |
| `start_date_to` | `date \| None` | `start_date_to` | No | Yes | `None` | — | — | — |
| `end_date_from` | `date \| None` | `end_date_from` | No | Yes | `None` | — | — | — |
| `end_date_to` | `date \| None` | `end_date_to` | No | Yes | `None` | — | — | — |
| `label_slugs` | `list[str]` | `label_slugs` | No | No | factory: `list` | max_length=100 | — | — |
| `label_group_keys` | `list[str]` | `label_group_keys` | No | No | factory: `list` | max_length=100 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_page_scope` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentPipelinePageQuery (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["get_agent_pipeline_page (backend/app/routers/agent.py)"]
    n3["has_task_filters (backend/app/services/pipeline_filters.py)"]
    n4["task_matches_pipeline_filters (backend/app/services/pipeline_filters.py)"]
    n5["PipelineReadService._cursor_position (backend/app/services/pipeline_read_service.py)"]
    n6["PipelineReadService.page (backend/app/services/pipeline_read_service.py)"]
    n7["test_pipeline_pages_are_complete_and_scope_bound_above_legacy_cap (backend/tests/test_pipeline_row_cap.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/pipeline_filters.md"
    click n4 "../modules/pipeline_filters.md"
    click n5 "../modules/pipeline_read_service.md"
    click n6 "../modules/pipeline_read_service.md"
    click n7 "../modules/test_pipeline_row_cap.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 1 | `agent`, `agent_ready`, `assignee_id`, `backlog`, `cursor`, `end_date_from`, `end_date_to`, `filter_project_id`, `has_dependency`, `is_blocked`, `is_iteration_overflow`, `is_overdue` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_agent_pipeline_page` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `has_task_filters` | type_reference | [pipeline_filters](../modules/pipeline_filters.md) | — |
| `task_matches_pipeline_filters` | type_reference | [pipeline_filters](../modules/pipeline_filters.md) | — |
| `PipelineReadService._cursor_position` | type_reference | [pipeline_read_service](../modules/pipeline_read_service.md) | — |
| `PipelineReadService.page` | type_reference | [pipeline_read_service](../modules/pipeline_read_service.md) | — |
| `test_pipeline_pages_are_complete_and_scope_bound_above_legacy_cap` | call | [test_pipeline_row_cap](../modules/test_pipeline_row_cap.md) | 1 |
