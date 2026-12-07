# PrerequisiteAcceptanceFlag

**Location:** `backend/app/schemas/task.py:195`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task](../modules/schemas_task.md)

## Description

A prerequisite this work started on while it was accepted, awaiting merge, whose acceptance later changed.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `title` | `str` | `title` | Yes | No | — | — | — | — |
| `reason` | `Literal['acceptance_withdrawn', 'acceptance_superseded']` | `reason` | Yes | No | — | — | — | acceptance_withdrawn: the prerequisite has no current approval any more (rejected, resubmitted, reopened or canceled). acceptance_superseded: a newer approval of another candidate replaced the one this work started on. |
| `approval_id` | `Optional[int]` | `approval_id` | No | Yes | `None` | — | — | The approval the start relied on. |
| `current_approval_id` | `Optional[int]` | `current_approval_id` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PrerequisiteAcceptanceFlag (backend/app/schemas/task.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/gantt.py"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_task.md"
    click n2 "../modules/schemas_gantt.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task](../modules/schemas_task.md) | 0 | `approval_id`, `current_approval_id`, `reason`, `task_id`, `title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `gantt` | import | [schemas_gantt](../modules/schemas_gantt.md) | — |
