# DeliveryChecks

**Location:** `backend/app/schemas/delivery_evidence.py:45`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)

## Description

Check runs GitHub reported for exactly the submitted commit.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `state` | `Literal['unknown', 'none', 'pending', 'success', 'failure']` | `state` | No | No | `'unknown'` | — | — | — |
| `total` | `Optional[int]` | `total` | No | Yes | `_detail()` | — | — | — |
| `observed_at` | `Optional[datetime]` | `observed_at` | No | Yes | `_detail('When the refresh that stored these checks read them.')` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryChecks (backend/app/schemas/delivery_evidence.py)"]
    n1["BaseModel"]
    n2["_pull_facts (backend/app/services/delivery_evidence.py)"]
    n3["delivery_evidence (backend/app/services/delivery_evidence.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_delivery_evidence.md"
    click n2 "../modules/services_delivery_evidence.md"
    click n3 "../modules/services_delivery_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md) | 0 | `observed_at`, `state`, `total` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_pull_facts` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 1 |
| `delivery_evidence` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 1 |
