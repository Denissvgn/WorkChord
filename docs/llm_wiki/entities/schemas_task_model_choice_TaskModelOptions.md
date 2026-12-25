# TaskModelOptions

**Location:** `backend/app/schemas/task_model_choice.py:38`
**Kind:** Pydantic model
**Bases:** `ModelTask`
**Module:** [schemas_task_model_choice](../modules/schemas_task_model_choice.md)

## Description

_Auto-generated from `TaskModelOptions` in `backend/app/schemas/task_model_choice.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `options` | `list[ModelOption]` | `options` | Yes | No | — | — | — | — |
| `team_id` | `int \| None` | `team_id` | No | Yes | `None` | — | — | — |
| `team_source` | `str \| None` | `team_source` | No | Yes | `None` | — | — | — |
| `next_after_binding_id` | `int \| None` | `next_after_binding_id` | No | Yes | `None` | — | — | — |
| `planned_actor_id` | `int \| None` | `planned_actor_id` | No | Yes | `None` | — | — | — |
| `planned_binding_id` | `int \| None` | `planned_binding_id` | No | Yes | `None` | — | — | — |
| `planned_catalog_key` | `str \| None` | `planned_catalog_key` | No | Yes | `None` | — | — | — |
| `planned_stale` | `bool` | `planned_stale` | No | No | `False` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskModelOptions (backend/app/schemas/task_model_choice.py)"]
    n1["ModelTask (backend/app/schemas/task_model_choice.py)"]
    n2["task_model_options (backend/app/routers/task_domain.py)"]
    n3["backend/app/services/task_model_choice.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_task_model_choice.md"
    click n1 "../modules/schemas_task_model_choice.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/services_task_model_choice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_model_choice](../modules/schemas_task_model_choice.md) | 0 | `next_after_binding_id`, `options`, `planned_actor_id`, `planned_binding_id`, `planned_catalog_key`, `planned_stale`, `team_id`, `team_source` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ModelTask` | [schemas_task_model_choice](../modules/schemas_task_model_choice.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `task_model_options` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `task_model_choice` | import | [services_task_model_choice](../modules/services_task_model_choice.md) | — |
