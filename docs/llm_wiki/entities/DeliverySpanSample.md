# DeliverySpanSample

**Location:** `backend/app/schemas/delivery_time.py:246`
**Kind:** Pydantic model
**Bases:** `DeliverySample`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliverySpanSample` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `unknown` | `int` | `unknown` | Yes | No | — | — | — | Tasks whose span has ended but cannot be measured. |
| `open` | `int` | `open` | Yes | No | — | — | — | Tasks not accepted yet. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliverySpanSample (backend/app/schemas/delivery_time.py)"]
    n1["DeliverySample (backend/app/schemas/delivery_time.py)"]
    n0 --> n1
    click n0 "../modules/schemas_delivery_time.md"
    click n1 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `open`, `unknown` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `DeliverySample` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |
