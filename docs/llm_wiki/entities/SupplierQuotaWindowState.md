# SupplierQuotaWindowState

**Location:** `backend/app/models/supplier_quota.py:151`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

One instance of a window, from ``starts_at`` until ``resets_at``.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `window_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_quota_windows.id', ondelete='RESTRICT'), nullable=False)` | — |
| `starts_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False)` | — |
| `resets_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False)` | — |
| `used` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False, default=Decimal('0'))` | — |
| `estimated` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False, default=Decimal('0'))` | — |
| `reserved` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False, default=Decimal('0'))` | — |
| `last_source` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `last_observed_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaWindowState (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/supplier_capacity_service.py"]
    n4["backend/app/services/supplier_limit_service.py"]
    n5["next_instance (backend/app/services/supplier_quota_service.py)"]
    n6["SupplierQuotaService._close (backend/app/services/supplier_quota_service.py)"]
    n7["SupplierQuotaService._entry (backend/app/services/supplier_quota_service.py)"]
    n8["SupplierQuotaService._latest_state (backend/app/services/supplier_quota_service.py)"]
    n9["SupplierQuotaService._move_reset (backend/app/services/supplier_quota_service.py)"]
    n10["SupplierQuotaService._new_state (backend/app/services/supplier_quota_service.py)"]
    n11["SupplierQuotaService._reset_assumed (backend/app/services/supplier_quota_service.py)"]
    n12["SupplierQuotaService._state_view (backend/app/services/supplier_quota_service.py)"]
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
    click n0 "../modules/models_supplier_quota.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/supplier_capacity_service.md"
    click n4 "../modules/supplier_limit_service.md"
    click n5 "../modules/supplier_quota_service.md"
    click n6 "../modules/supplier_quota_service.md"
    click n7 "../modules/supplier_quota_service.md"
    click n8 "../modules/supplier_quota_service.md"
    click n9 "../modules/supplier_quota_service.md"
    click n10 "../modules/supplier_quota_service.md"
    click n11 "../modules/supplier_quota_service.md"
    click n12 "../modules/supplier_quota_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `created_at`, `estimated`, `id`, `last_observed_at`, `last_source`, `reserved`, `resets_at`, `revision`, `starts_at`, `updated_at`, `used`, `window_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `supplier_capacity_service` | import | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `supplier_limit_service` | import | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `next_instance` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._close` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._entry` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._latest_state` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._move_reset` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._new_state` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService._new_state` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._reset_assumed` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._state_view` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |

> References: showing 12 of 24 logical references; 12 omitted by the 12-row generated summary limit.
