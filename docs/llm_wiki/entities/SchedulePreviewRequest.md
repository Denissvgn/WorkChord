# SchedulePreviewRequest

**Location:** `backend/app/schemas/gantt.py:249`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_gantt](../modules/schemas_gantt.md)

## Description

Sandbox edits to dry-run through the real scheduler.

``changes`` uses the same item shape as the batch-update endpoint so a
preview exercises exactly the payload a later apply would send.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `changes` | `list[TaskBatchUpdateItem]` | `changes` | No | No | `[]` | — | — | — |
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | — | — | — |
| `expected_planning_revision` | `Optional[int]` | `expected_planning_revision` | No | Yes | `None` | — | — | — |
| `rebaseline_reason` | `Optional[str]` | `rebaseline_reason` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SchedulePreviewRequest (backend/app/schemas/gantt.py)"]
    n1["BaseModel"]
    n2["preview_iteration_schedule (backend/app/routers/gantt.py)"]
    n3["test_reassigned_tasks_preview_and_apply_without_capacity_refusal (backend/tests/test_scheduler_dependencies.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_gantt.md"
    click n2 "../modules/routers_gantt.md"
    click n3 "../modules/test_scheduler_dependencies.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_gantt](../modules/schemas_gantt.md) | 0 | `changes`, `expected_planning_revision`, `expected_revision`, `rebaseline_reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `preview_iteration_schedule` | type_reference | [routers_gantt](../modules/routers_gantt.md) | — |
| `test_reassigned_tasks_preview_and_apply_without_capacity_refusal` | call | [test_scheduler_dependencies](../modules/test_scheduler_dependencies.md) | 1 |
