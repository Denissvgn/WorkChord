# IterationDeliveryTimeResponse

**Location:** `backend/app/schemas/delivery_time.py:269`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `IterationDeliveryTimeResponse` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `iteration_id` | `int` | `iteration_id` | Yes | No | — | — | — | — |
| `tasks_counted` | `int` | `tasks_counted` | Yes | No | — | — | — | Leaf tasks in the iteration now, without withdrawn ones. |
| `canceled_tasks` | `int` | `canceled_tasks` | Yes | No | — | — | — | — |
| `superseded_tasks` | `int` | `superseded_tasks` | Yes | No | — | — | — | — |
| `complete_histories` | `int` | `complete_histories` | Yes | No | — | — | — | — |
| `tasks_without_pull_request` | `int` | `tasks_without_pull_request` | Yes | No | — | — | — | — |
| `first_commit_to_acceptance` | `DeliverySpanSample` | `first_commit_to_acceptance` | Yes | No | — | — | — | — |
| `acceptance_to_deployment` | `DeliverySpanSample` | `acceptance_to_deployment` | Yes | No | — | — | — | — |
| `stages` | `list[DeliveryIterationStage]` | `stages` | Yes | No | — | — | — | — |
| `waits` | `list[DeliveryWaitSample]` | `waits` | Yes | No | — | — | — | — |
| `largest_waits` | `list[DeliveryTimeEntry]` | `largest_waits` | Yes | No | — | — | — | — |
| `open_waits` | `list[DeliveryTimeEntry]` | `open_waits` | Yes | No | — | — | — | — |
| `tasks` | `list[DeliveryTimeTask]` | `tasks` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationDeliveryTimeResponse (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["iteration_delivery_time (backend/app/routers/task_domain.py)"]
    n3["DeliveryTimeService.for_iteration (backend/app/services/delivery_time_service.py)"]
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
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `acceptance_to_deployment`, `canceled_tasks`, `complete_histories`, `first_commit_to_acceptance`, `iteration_id`, `largest_waits`, `open_waits`, `stages`, `superseded_tasks`, `tasks`, `tasks_counted`, `tasks_without_pull_request` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_delivery_time` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `DeliveryTimeService.for_iteration` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
