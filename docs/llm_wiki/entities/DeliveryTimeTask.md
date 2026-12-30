# DeliveryTimeTask

**Location:** `backend/app/schemas/delivery_time.py:261`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryTimeTask` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `history` | `Literal['complete', 'incomplete']` | `history` | Yes | No | — | — | — | — |
| `first_commit_to_acceptance` | `DeliverySpan` | `first_commit_to_acceptance` | Yes | No | — | — | — | — |
| `acceptance_to_deployment` | `DeliverySpan` | `acceptance_to_deployment` | Yes | No | — | — | — | — |
| `largest_wait` | `Optional[DeliveryTimeEntry]` | `largest_wait` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryTimeTask (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `acceptance_to_deployment`, `first_commit_to_acceptance`, `history`, `largest_wait`, `task_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
