# ModelTaskPage

**Location:** `backend/app/schemas/task_model_choice.py:15`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_model_choice](../modules/schemas_task_model_choice.md)

## Description

_Auto-generated from `ModelTaskPage` in `backend/app/schemas/task_model_choice.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `items` | `list[ModelTask]` | `items` | Yes | No | — | — | — | — |
| `next_after_id` | `int \| None` | `next_after_id` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelTaskPage (backend/app/schemas/task_model_choice.py)"]
    n1["BaseModel"]
    n2["tasks_needing_model (backend/app/routers/task_domain.py)"]
    n3["TaskModelChoiceService.pending (backend/app/services/task_model_choice.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_task_model_choice.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/services_task_model_choice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_model_choice](../modules/schemas_task_model_choice.md) | 0 | `items`, `next_after_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `tasks_needing_model` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `TaskModelChoiceService.pending` | call | [services_task_model_choice](../modules/services_task_model_choice.md) | 1 |
