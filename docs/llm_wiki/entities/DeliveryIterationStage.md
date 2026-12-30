# DeliveryIterationStage

**Location:** `backend/app/schemas/delivery_time.py:256`
**Kind:** Pydantic model
**Bases:** `DeliveryStageTime`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryIterationStage` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `tasks` | `int` | `tasks` | Yes | No | — | — | — | Tasks with a timed entry in this stage. |
| `median_task_seconds` | `Optional[int]` | `median_task_seconds` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryIterationStage (backend/app/schemas/delivery_time.py)"]
    n1["DeliveryStageTime (backend/app/schemas/delivery_time.py)"]
    n0 --> n1
    click n0 "../modules/schemas_delivery_time.md"
    click n1 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `median_task_seconds`, `tasks` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `DeliveryStageTime` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |
