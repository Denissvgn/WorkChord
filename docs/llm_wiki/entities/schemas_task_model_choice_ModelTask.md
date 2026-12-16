# ModelTask

**Location:** `backend/app/schemas/task_model_choice.py:5`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_model_choice](../modules/schemas_task_model_choice.md)

## Description

_Auto-generated from `ModelTask` in `backend/app/schemas/task_model_choice.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `title` | `str` | `title` | Yes | No | — | — | — | — |
| `project_id` | `int \| None` | `project_id` | Yes | Yes | — | — | — | — |
| `iteration_id` | `int \| None` | `iteration_id` | Yes | Yes | — | — | — | — |
| `version` | `int` | `version` | Yes | No | — | — | — | — |
| `assignee_id` | `int \| None` | `assignee_id` | Yes | Yes | — | — | — | — |
| `reason` | `str \| None` | `reason` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelTask (backend/app/schemas/task_model_choice.py)"]
    n1["BaseModel"]
    n2["TaskModelOptions (backend/app/schemas/task_model_choice.py)"]
    n3["_task_info (backend/app/services/task_model_choice.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_task_model_choice.md"
    click n2 "../modules/schemas_task_model_choice.md"
    click n3 "../modules/services_task_model_choice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_model_choice](../modules/schemas_task_model_choice.md) | 0 | `assignee_id`, `iteration_id`, `project_id`, `reason`, `task_id`, `title`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `TaskModelOptions` | [schemas_task_model_choice](../modules/schemas_task_model_choice.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_task_info` | call | [services_task_model_choice](../modules/services_task_model_choice.md) | 1 |
