# DeliveryMissing

**Location:** `backend/app/schemas/delivery_time.py:219`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

_Auto-generated from `DeliveryMissing` in `backend/app/schemas/delivery_time.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `stage` | `str` | `stage` | Yes | No | — | — | — | — |
| `code` | `str` | `code` | Yes | No | — | — | — | — |
| `runs` | `Optional[int]` | `runs` | No | Yes | `None` | — | — | How many workflow runs were left unread. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryMissing (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `code`, `runs`, `stage` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
