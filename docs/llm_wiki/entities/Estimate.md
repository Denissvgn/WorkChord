# Estimate

**Location:** `backend/app/services/subscription_learning.py:33`
**Kind:** Class
**Bases:** —
**Module:** [subscription_learning](../modules/subscription_learning.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Estimate` in `backend/app/services/subscription_learning.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `count` | `int` | `0` | — |
| `hours` | `Decimal` | `ZERO` | — |
| `censored` | `int` | `0` | — |
| `lower` | `Decimal \| None` | `None` | — |
| `upper` | `Decimal \| None` | `None` | — |
| `confidence` | `str` | `'insufficient'` | — |
| `rate` | `Decimal \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `summary` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Estimate (backend/app/services/subscription_learning.py)"]
    n1["estimate (backend/app/services/subscription_learning.py)"]
    n2["SupplierCapacityService._calculate (backend/app/services/supplier_capacity_service.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/subscription_learning.md"
    click n1 "../modules/subscription_learning.md"
    click n2 "../modules/supplier_capacity_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [subscription_learning](../modules/subscription_learning.md) | 1 | `censored`, `confidence`, `count`, `hours`, `lower`, `rate`, `upper` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `estimate` | call | [subscription_learning](../modules/subscription_learning.md) | 2 |
| `estimate` | type_reference | [subscription_learning](../modules/subscription_learning.md) | — |
| `SupplierCapacityService._calculate` | call | [supplier_capacity_service](../modules/supplier_capacity_service.md) | 1 |
