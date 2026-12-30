# DeliveryTimeResponse

**Location:** `backend/app/schemas/delivery_time.py:225`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryTimeResponse` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `history` | `Literal['complete', 'incomplete']` | `history` | Yes | No | — | — | — | — |
| `missing` | `list[DeliveryMissing]` | `missing` | Yes | No | — | — | — | — |
| `submitted_at` | `Optional[datetime]` | `submitted_at` | Yes | Yes | — | — | — | — |
| `merged_at` | `Optional[datetime]` | `merged_at` | Yes | Yes | — | — | — | — |
| `first_commit_to_acceptance` | `DeliverySpan` | `first_commit_to_acceptance` | Yes | No | — | — | — | — |
| `acceptance_to_deployment` | `DeliverySpan` | `acceptance_to_deployment` | Yes | No | — | — | — | — |
| `stages` | `list[DeliveryStageTime]` | `stages` | Yes | No | — | — | — | — |
| `largest_waits` | `list[DeliveryTimeEntry]` | `largest_waits` | Yes | No | — | — | — | — |
| `open_waits` | `list[DeliveryTimeEntry]` | `open_waits` | Yes | No | — | — | — | — |
| `entries` | `list[DeliveryTimeEntry]` | `entries` | Yes | No | — | — | — | — |
| `entries_truncated` | `bool` | `entries_truncated` | Yes | No | — | — | — | Whether more entries exist than are listed. The totals use all. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryTimeResponse (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["iteration_delivery_time (backend/app/routers/task_domain.py)"]
    n3["task_delivery_time (backend/app/routers/task_domain.py)"]
    n4["DeliveryTimeService.for_iteration (backend/app/services/delivery_time_service.py)"]
    n5["DeliveryTimeService.for_task (backend/app/services/delivery_time_service.py)"]
    n6["backend/tests/test_delivery_time_routes.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/delivery_time_service.md"
    click n5 "../modules/delivery_time_service.md"
    click n6 "../modules/test_delivery_time_routes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `acceptance_to_deployment`, `entries`, `entries_truncated`, `first_commit_to_acceptance`, `history`, `largest_waits`, `merged_at`, `missing`, `open_waits`, `stages`, `submitted_at`, `task_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_delivery_time` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `task_delivery_time` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `DeliveryTimeService.for_iteration` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `DeliveryTimeService.for_task` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `test_delivery_time_routes` | import | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) | — |
