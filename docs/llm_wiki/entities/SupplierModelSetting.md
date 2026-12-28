# SupplierModelSetting

**Location:** `backend/app/models/supplier_quota.py:303`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

How fast one catalog model (and effort) consumes an account's quota, per hour of planned work.

``weight_per_hour`` is the weight in use: the person-entered weight while
one is set, else the learned rate from the model's qualified samples once there
are enough of them, else null (the model is still learning).

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `catalog_entry_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_model_catalog_entries.id', ondelete='RESTRICT'), nullable=False)` | — |
| `weight_per_hour` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `weight_source` | `Mapped[Optional[str]]` | `mapped_column(String(20), nullable=True)` | — |
| `person_weight` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `measured_weight` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `sample_count` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=0, server_default=text('0'))` | — |
| `default_target_utilization_percent` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierModelSetting (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/agent_model_catalog_service.py"]
    n4["backend/app/services/model_catalog_cleanup.py"]
    n5["SupplierCapacityService._apply_weight (backend/app/services/supplier_capacity_service.py)"]
    n6["SupplierCapacityService._measure (backend/app/services/supplier_capacity_service.py)"]
    n7["SupplierCapacityService._setting (backend/app/services/supplier_capacity_service.py)"]
    n8["SupplierCapacityService.refresh_weight (backend/app/services/supplier_capacity_service.py)"]
    n9["SupplierCapacityService.set_model (backend/app/services/supplier_capacity_service.py)"]
    n10["_agent (backend/tests/test_quota_planning.py)"]
    n11["test_old_subscription_median_cannot_silently_clear_a_planning_warning (backend/tests/test_quota_planning.py)"]
    n12["backend/tests/test_row_occupied_days_quota.py"]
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
    click n3 "../modules/agent_model_catalog_service.md"
    click n4 "../modules/model_catalog_cleanup.md"
    click n5 "../modules/supplier_capacity_service.md"
    click n6 "../modules/supplier_capacity_service.md"
    click n7 "../modules/supplier_capacity_service.md"
    click n8 "../modules/supplier_capacity_service.md"
    click n9 "../modules/supplier_capacity_service.md"
    click n10 "../modules/test_quota_planning.md"
    click n11 "../modules/test_quota_planning.md"
    click n12 "../modules/test_row_occupied_days_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `catalog_entry_id`, `created_at`, `default_target_utilization_percent`, `id`, `measured_weight`, `person_weight`, `revision`, `sample_count`, `updated_at`, `weight_per_hour`, `weight_source` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_model_catalog_service` | import | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `model_catalog_cleanup` | import | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) | — |
| `SupplierCapacityService._apply_weight` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService._measure` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService._setting` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierCapacityService.refresh_weight` | call | [supplier_capacity_service](../modules/supplier_capacity_service.md) | 1 |
| `SupplierCapacityService.set_model` | call | [supplier_capacity_service](../modules/supplier_capacity_service.md) | 1 |
| `SupplierCapacityService.set_model` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `_agent` | call | [test_quota_planning](../modules/test_quota_planning.md) | 1 |
| `test_old_subscription_median_cannot_silently_clear_a_planning_warning` | call | [test_quota_planning](../modules/test_quota_planning.md) | 1 |
| `test_row_occupied_days_quota` | import | [test_row_occupied_days_quota](../modules/test_row_occupied_days_quota.md) | — |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.
