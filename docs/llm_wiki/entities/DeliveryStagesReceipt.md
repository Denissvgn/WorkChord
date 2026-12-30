# DeliveryStagesReceipt

**Location:** `backend/app/schemas/delivery_time.py:135`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryStagesReceipt` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `recorded` | `int` | `recorded` | Yes | No | — | — | — | Entries that added a fact. |
| `unchanged` | `int` | `unchanged` | Yes | No | — | — | — | Entries that said nothing new; repeating a report changes nothing. |
| `voided` | `int` | `voided` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryStagesReceipt (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["record_delivery_stages (backend/app/routers/task_domain.py)"]
    n3["DeliveryTimeService.record (backend/app/services/delivery_time_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/delivery_time_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `recorded`, `task_id`, `unchanged`, `voided` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_delivery_stages` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `DeliveryTimeService.record` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
| `DeliveryTimeService.record` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
