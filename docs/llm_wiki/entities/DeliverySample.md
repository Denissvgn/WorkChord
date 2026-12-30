# DeliverySample

**Location:** `backend/app/schemas/delivery_time.py:240`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliverySample` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `count` | `int` | `count` | Yes | No | — | — | — | — |
| `median_seconds` | `Optional[int]` | `median_seconds` | Yes | Yes | — | — | — | — |
| `longest_seconds` | `Optional[int]` | `longest_seconds` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliverySample (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["DeliverySpanSample (backend/app/schemas/delivery_time.py)"]
    n3["DeliveryWaitSample (backend/app/schemas/delivery_time.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n2 "../modules/schemas_delivery_time.md"
    click n3 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `count`, `longest_seconds`, `median_seconds` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `DeliverySpanSample` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |
| Subclass | `DeliveryWaitSample` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |
