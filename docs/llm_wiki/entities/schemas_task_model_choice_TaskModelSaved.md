# TaskModelSaved

**Location:** `backend/app/schemas/task_model_choice.py:58`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_model_choice](../modules/schemas_task_model_choice.md)

## Description

_Auto-generated from `TaskModelSaved` in `backend/app/schemas/task_model_choice.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `version` | `int` | `version` | Yes | No | — | — | — | — |
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | — |
| `binding_id` | `int` | `binding_id` | Yes | No | — | — | — | — |
| `catalog_key` | `str` | `catalog_key` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskModelSaved (backend/app/schemas/task_model_choice.py)"]
    n1["BaseModel"]
    n2["choose_task_model (backend/app/routers/task_domain.py)"]
    n3["TaskModelChoiceService.save (backend/app/services/task_model_choice.py)"]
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
| [schemas_task_model_choice](../modules/schemas_task_model_choice.md) | 0 | `actor_id`, `binding_id`, `catalog_key`, `task_id`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `choose_task_model` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `TaskModelChoiceService.save` | call | [services_task_model_choice](../modules/services_task_model_choice.md) | 1 |
