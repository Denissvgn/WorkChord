# SupplierQuotaWindow

**Location:** `backend/app/models/supplier_quota.py:129`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

A window of an account: ``weekly`` (and weekly sub-limits) for subscriptions, ``month`` for API.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `key` | `Mapped[str]` | `mapped_column(String(60), nullable=False)` | — |
| `applies_to` | `Mapped[list[Any]]` | `mapped_column(JSON, nullable=False, default=list)` | — |
| `quota_limit` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaWindow (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["QuotaPlanner._instances (backend/app/services/quota_planning.py)"]
    n4["QuotaPlanner._observed (backend/app/services/quota_planning.py)"]
    n5["_applies (backend/app/services/supplier_capacity_service.py)"]
    n6["SupplierCapacityService._model_windows (backend/app/services/supplier_capacity_service.py)"]
    n7["SupplierCapacityService._window_view (backend/app/services/supplier_capacity_service.py)"]
    n8["SupplierCapacityService.observe_window (backend/app/services/supplier_capacity_service.py)"]
    n9["backend/app/services/supplier_limit_service.py"]
    n10["next_instance (backend/app/services/supplier_quota_service.py)"]
    n11["observe_window (backend/app/services/supplier_quota_service.py)"]
    n12["SupplierQuotaService._apply_measured_window (backend/app/services/supplier_quota_service.py)"]
    n13["SupplierQuotaService._clear_session_limits (backend/app/services/supplier_quota_service.py)"]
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
    click n0 "../modules/models_supplier_quota.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/quota_planning.md"
    click n4 "../modules/quota_planning.md"
    click n5 "../modules/supplier_capacity_service.md"
    click n6 "../modules/supplier_capacity_service.md"
    click n7 "../modules/supplier_capacity_service.md"
    click n8 "../modules/supplier_capacity_service.md"
    click n9 "../modules/supplier_limit_service.md"
    click n10 "../modules/supplier_quota_service.md"
    click n11 "../modules/supplier_quota_service.md"
    click n12 "../modules/supplier_quota_service.md"
    click n13 "../modules/supplier_quota_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `applies_to`, `created_at`, `id`, `key`, `quota_limit`, `revision`, `updated_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `QuotaPlanner._instances` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._observed` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `_applies` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService._model_windows` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService._window_view` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService.observe_window` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `supplier_limit_service` | import | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `next_instance` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `observe_window` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._apply_measured_window` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService._clear_session_limits` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |

> References: showing 12 of 41 logical references; 29 omitted by the 12-row generated summary limit.
