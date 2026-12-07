# SupplierQuotaError

**Location:** `backend/app/services/supplier_quota_service.py:64`
**Kind:** Class
**Bases:** `RuntimeError`
**Module:** [supplier_quota_service](../modules/supplier_quota_service.md)

## Description

A refusal with a stable code, an HTTP status and the context needed to act on it.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str, status: int = 409, **context: Any)` | — | — |
| `detail` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaError (backend/app/services/supplier_quota_service.py)"]
    n1["RuntimeError"]
    n2["backend/app/routers/supplier_accounts.py"]
    n3["SupplierCapacityService.read (backend/app/services/supplier_capacity_service.py)"]
    n4["SupplierCapacityService.set_model (backend/app/services/supplier_capacity_service.py)"]
    n5["SupplierLimitService.check_total_change (backend/app/services/supplier_limit_service.py)"]
    n6["SupplierLimitService.list_allocations (backend/app/services/supplier_limit_service.py)"]
    n7["SupplierLimitService.remove_allocation (backend/app/services/supplier_limit_service.py)"]
    n8["SupplierLimitService.set_allocation (backend/app/services/supplier_limit_service.py)"]
    n9["SupplierQuotaService._apply_measured_window (backend/app/services/supplier_quota_service.py)"]
    n10["SupplierQuotaService._auto_account (backend/app/services/supplier_quota_service.py)"]
    n11["SupplierQuotaService._check_revision (backend/app/services/supplier_quota_service.py)"]
    n12["SupplierQuotaService._key_free (backend/app/services/supplier_quota_service.py)"]
    n13["SupplierQuotaService._window (backend/app/services/supplier_quota_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/supplier_quota_service.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_capacity_service.md"
    click n4 "../modules/supplier_capacity_service.md"
    click n5 "../modules/supplier_limit_service.md"
    click n6 "../modules/supplier_limit_service.md"
    click n7 "../modules/supplier_limit_service.md"
    click n8 "../modules/supplier_limit_service.md"
    click n9 "../modules/supplier_quota_service.md"
    click n10 "../modules/supplier_quota_service.md"
    click n11 "../modules/supplier_quota_service.md"
    click n12 "../modules/supplier_quota_service.md"
    click n13 "../modules/supplier_quota_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplier_quota_service](../modules/supplier_quota_service.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RuntimeError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `supplier_accounts` | import | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierCapacityService.read` | call | [supplier_capacity_service](../modules/supplier_capacity_service.md) | 1 |
| `SupplierCapacityService.set_model` | call | [supplier_capacity_service](../modules/supplier_capacity_service.md) | 2 |
| `SupplierLimitService.check_total_change` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 2 |
| `SupplierLimitService.list_allocations` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 1 |
| `SupplierLimitService.remove_allocation` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 1 |
| `SupplierLimitService.set_allocation` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 4 |
| `SupplierQuotaService._apply_measured_window` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService._auto_account` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService._check_revision` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService._key_free` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService._window` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |

> References: showing 12 of 25 logical references; 13 omitted by the 12-row generated summary limit.
