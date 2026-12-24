# SubscriptionLearning

**Location:** `backend/app/schemas/supplier_quota.py:411`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SubscriptionLearning` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `confidence` | `Literal['insufficient', 'coarse', 'variable', 'sufficient']` | `confidence` | Yes | No | — | — | — | — |
| `active_hours` | `Decimal` | `active_hours` | Yes | No | — | — | — | — |
| `censored_count` | `int` | `censored_count` | Yes | No | — | — | — | — |
| `lower_per_hour` | `Decimal \| None` | `lower_per_hour` | Yes | Yes | — | — | — | — |
| `upper_per_hour` | `Decimal \| None` | `upper_per_hour` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SubscriptionLearning (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `active_hours`, `censored_count`, `confidence`, `lower_per_hour`, `upper_per_hour` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
