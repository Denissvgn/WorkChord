# CostPosition

**Location:** `backend/app/services/supplier_limit_service.py:91`
**Kind:** Class
**Bases:** —
**Module:** [supplier_limit_service](../modules/supplier_limit_service.md)

**Decorators:** `@dataclass`

## Description

Where an API account (and one of its agents) stands in the current month, read fresh from the database.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `account_id` | `int` | *required* | — |
| `account_key` | `str` | *required* | — |
| `currency` | `Optional[str]` | *required* | — |
| `state_id` | `Optional[int]` | *required* | — |
| `resets_at` | `datetime` | *required* | — |
| `total` | `Decimal` | *required* | — |
| `spent` | `Decimal` | *required* | — |
| `reserved` | `Decimal` | *required* | — |
| `min_reservation` | `Decimal` | *required* | — |
| `actor_id` | `Optional[int]` | `None` | — |
| `allocation` | `Optional[Decimal]` | `None` | — |
| `agent_spent` | `Decimal` | `ZERO` | — |
| `agent_reserved` | `Decimal` | `ZERO` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `remaining` | `() -> Decimal` | `@property` | — |
| `agent_remaining` | `() -> Optional[Decimal]` | `@property` | — |
| `total_reached` | `() -> bool` | `@property` | No room for even the smallest reservation once what was spent is counted. |
| `allocation_reached` | `() -> bool` | `@property` | — |
| `context` | `(requested: Optional[Decimal] = None, limit: Optional[str] = None) -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CostPosition (backend/app/services/supplier_limit_service.py)"]
    n1["_allocation_view (backend/app/services/supplier_limit_service.py)"]
    n2["SupplierLimitService._cost_refusal (backend/app/services/supplier_limit_service.py)"]
    n3["SupplierLimitService.agent_positions (backend/app/services/supplier_limit_service.py)"]
    n4["SupplierLimitService.position (backend/app/services/supplier_limit_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/supplier_limit_service.md"
    click n1 "../modules/supplier_limit_service.md"
    click n2 "../modules/supplier_limit_service.md"
    click n3 "../modules/supplier_limit_service.md"
    click n4 "../modules/supplier_limit_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplier_limit_service](../modules/supplier_limit_service.md) | 5 | `account_id`, `account_key`, `actor_id`, `agent_reserved`, `agent_spent`, `allocation`, `currency`, `min_reservation`, `reserved`, `resets_at`, `spent`, `state_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_allocation_view` | type_reference | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `SupplierLimitService._cost_refusal` | type_reference | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `SupplierLimitService.agent_positions` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 1 |
| `SupplierLimitService.agent_positions` | type_reference | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `SupplierLimitService.position` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 1 |
| `SupplierLimitService.position` | type_reference | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
