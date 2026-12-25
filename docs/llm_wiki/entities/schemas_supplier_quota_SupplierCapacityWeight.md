# SupplierCapacityWeight

**Location:** `backend/app/schemas/supplier_quota.py:533`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

Quota units per hour of planned work: the weight in use, the person's entry and the measured suggestion.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `weight_per_hour` | `Optional[Decimal]` | `weight_per_hour` | Yes | Yes | — | — | — | — |
| `source` | `Optional[Literal['measured', 'person']]` | `source` | Yes | Yes | — | — | — | — |
| `person_weight` | `Optional[Decimal]` | `person_weight` | Yes | Yes | — | — | — | — |
| `suggested_weight_per_hour` | `Optional[Decimal]` | `suggested_weight_per_hour` | Yes | Yes | — | — | — | — |
| `sample_count` | `int` | `sample_count` | Yes | No | — | — | — | — |
| `samples_required` | `int` | `samples_required` | Yes | No | — | — | — | — |
| `revision` | `Optional[int]` | `revision` | Yes | Yes | — | — | — | — |
| `subscription_learning` | `SubscriptionLearning \| None` | `subscription_learning` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacityWeight (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `person_weight`, `revision`, `sample_count`, `samples_required`, `source`, `subscription_learning`, `suggested_weight_per_hour`, `weight_per_hour` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
