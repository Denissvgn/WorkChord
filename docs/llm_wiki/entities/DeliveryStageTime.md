# DeliveryStageTime

**Location:** `backend/app/schemas/delivery_time.py:187`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryStageTime` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `stage` | `str` | `stage` | Yes | No | — | — | — | — |
| `elapsed_seconds` | `Optional[int]` | `elapsed_seconds` | Yes | Yes | — | — | — | Time covered by at least one job; null when nothing was timed. |
| `job_seconds` | `Optional[int]` | `job_seconds` | Yes | Yes | — | — | — | The sum of all jobs, however much they overlap. |
| `queue_elapsed_seconds` | `Optional[int]` | `queue_elapsed_seconds` | Yes | Yes | — | — | — | Time in which at least one job waited for a runner. Jobs that were cancelled before they got one count too. |
| `queue_seconds` | `Optional[int]` | `queue_seconds` | Yes | Yes | — | — | — | The sum of these waits. |
| `timed` | `int` | `timed` | Yes | No | — | — | — | — |
| `unfinished` | `int` | `unfinished` | Yes | No | — | — | — | — |
| `unknown` | `int` | `unknown` | Yes | No | — | — | — | — |
| `failed` | `int` | `failed` | Yes | No | — | — | — | Failed and timed-out jobs. They stay in the totals. |
| `failed_seconds` | `int` | `failed_seconds` | Yes | No | — | — | — | — |
| `superseded` | `int` | `superseded` | Yes | No | — | — | — | Jobs of an earlier revision. They stay in the totals. |
| `superseded_seconds` | `int` | `superseded_seconds` | Yes | No | — | — | — | — |
| `released` | `int` | `released` | Yes | No | — | — | — | — |
| `voided` | `int` | `voided` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryStageTime (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["DeliveryIterationStage (backend/app/schemas/delivery_time.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n2 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `elapsed_seconds`, `failed`, `failed_seconds`, `job_seconds`, `queue_elapsed_seconds`, `queue_seconds`, `released`, `stage`, `superseded`, `superseded_seconds`, `timed`, `unfinished` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `DeliveryIterationStage` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |
