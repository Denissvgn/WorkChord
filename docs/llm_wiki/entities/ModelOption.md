# ModelOption

**Location:** `backend/app/schemas/task_model_choice.py:22`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_model_choice](../modules/schemas_task_model_choice.md)

## Description

_Auto-generated from `ModelOption` in `backend/app/schemas/task_model_choice.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | — |
| `actor_name` | `str` | `actor_name` | Yes | No | — | — | — | — |
| `binding_id` | `int` | `binding_id` | Yes | No | — | — | — | — |
| `binding_revision` | `int` | `binding_revision` | Yes | No | — | — | — | — |
| `catalog_key` | `str` | `catalog_key` | Yes | No | — | — | — | — |
| `model` | `str` | `model` | Yes | No | — | — | — | — |
| `assignee_id` | `int` | `assignee_id` | Yes | No | — | — | — | — |
| `effort` | `str` | `effort` | Yes | No | — | — | — | — |
| `quota_mode` | `str \| None` | `quota_mode` | Yes | Yes | — | — | — | — |
| `available_hours` | `float \| None` | `available_hours` | Yes | Yes | — | — | — | — |
| `reason` | `str \| None` | `reason` | Yes | Yes | — | — | — | — |
| `revision` | `str` | `revision` | Yes | No | — | — | — | — |
| `observation` | `QuotaObservation \| None` | `observation` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelOption (backend/app/schemas/task_model_choice.py)"]
    n1["BaseModel"]
    n2["TaskModelChoiceService.options (backend/app/services/task_model_choice.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_task_model_choice.md"
    click n2 "../modules/services_task_model_choice.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_model_choice](../modules/schemas_task_model_choice.md) | 0 | `actor_id`, `actor_name`, `assignee_id`, `available_hours`, `binding_id`, `binding_revision`, `catalog_key`, `effort`, `model`, `observation`, `quota_mode`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskModelChoiceService.options` | call | [services_task_model_choice](../modules/services_task_model_choice.md) | 1 |
