# SupplierAccount

**Location:** `backend/app/models/supplier_quota.py:84`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

_Auto-generated from `SupplierAccount` in `backend/app/models/supplier_quota.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `key` | `Mapped[str]` | `mapped_column(String(120), unique=True, nullable=False)` | — |
| `name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `provider` | `Mapped[str]` | `mapped_column(String(120), nullable=False)` | — |
| `harness` | `Mapped[Optional[str]]` | `mapped_column(String(40), nullable=True)` | — |
| `kind` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `quota_unit` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `currency` | `Mapped[Optional[str]]` | `mapped_column(String(3), nullable=True)` | — |
| `billing_cycle_day` | `Mapped[Optional[int]]` | `mapped_column(Integer, nullable=True)` | — |
| `default_target_utilization_percent` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False, default=Decimal('80'), server_default=text('80'))` | — |
| `default_run_percent` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False, default=Decimal('2'), server_default=text('2'))` | — |
| `default_run_charge` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `min_reservation` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `state` | `Mapped[str]` | `mapped_column(String(20), nullable=False, default='active', server_default='active')` | — |
| `created_by` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAccount (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["IterationModelTargetService._account_for (backend/app/services/quota_planning.py)"]
    n4["QuotaPlanner._allocation_units (backend/app/services/quota_planning.py)"]
    n5["QuotaPlanner._instances (backend/app/services/quota_planning.py)"]
    n6["QuotaPlanner._windows (backend/app/services/quota_planning.py)"]
    n7["SupplierCapacityService._actor_account (backend/app/services/supplier_capacity_service.py)"]
    n8["SupplierCapacityService._compute (backend/app/services/supplier_capacity_service.py)"]
    n9["SupplierCapacityService._measure (backend/app/services/supplier_capacity_service.py)"]
    n10["SupplierCapacityService.capacity (backend/app/services/supplier_capacity_service.py)"]
    n11["SupplierCapacityService.expected_charge (backend/app/services/supplier_capacity_service.py)"]
    n12["SupplierCapacityService.refresh_weight (backend/app/services/supplier_capacity_service.py)"]
    n13["SupplierCapacityService.samples (backend/app/services/supplier_capacity_service.py)"]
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
    click n5 "../modules/quota_planning.md"
    click n6 "../modules/quota_planning.md"
    click n7 "../modules/supplier_capacity_service.md"
    click n8 "../modules/supplier_capacity_service.md"
    click n9 "../modules/supplier_capacity_service.md"
    click n10 "../modules/supplier_capacity_service.md"
    click n11 "../modules/supplier_capacity_service.md"
    click n12 "../modules/supplier_capacity_service.md"
    click n13 "../modules/supplier_capacity_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `billing_cycle_day`, `created_at`, `created_by`, `currency`, `default_run_charge`, `default_run_percent`, `default_target_utilization_percent`, `harness`, `id`, `key`, `kind`, `min_reservation` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `IterationModelTargetService._account_for` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._allocation_units` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._instances` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `QuotaPlanner._windows` | type_reference | [quota_planning](../modules/quota_planning.md) | — |
| `SupplierCapacityService._actor_account` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService._compute` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService._measure` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService.capacity` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService.expected_charge` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService.refresh_weight` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService.samples` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |

> References: showing 12 of 70 logical references; 58 omitted by the 12-row generated summary limit.
