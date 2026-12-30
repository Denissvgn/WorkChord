# DeliveryParty

**Location:** `backend/app/schemas/delivery_time.py:142`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

Who reported or voided an entry; an id only, because names are read elsewhere.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `kind` | `Literal['agent', 'person', 'operator']` | `kind` | Yes | No | — | — | — | — |
| `id` | `Optional[int]` | `id` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryParty (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `id`, `kind` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
