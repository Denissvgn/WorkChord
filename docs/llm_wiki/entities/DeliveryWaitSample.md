# DeliveryWaitSample

**Location:** `backend/app/schemas/delivery_time.py:251`
**Kind:** Pydantic model
**Bases:** `DeliverySample`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryWaitSample` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `reason` | `str` | `reason` | Yes | No | — | — | — | — |
| `open` | `int` | `open` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryWaitSample (backend/app/schemas/delivery_time.py)"]
    n1["DeliverySample (backend/app/schemas/delivery_time.py)"]
    n0 --> n1
    click n0 "../modules/schemas_delivery_time.md"
    click n1 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `open`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `DeliverySample` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |
