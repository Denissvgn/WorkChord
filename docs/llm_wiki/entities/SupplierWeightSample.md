# SupplierWeightSample

**Location:** `backend/app/models/supplier_quota.py:275`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

Percent of a weekly window one run consumed per hour, from the measurements around it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `catalog_entry_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_model_catalog_entries.id', ondelete='RESTRICT'), nullable=False)` | — |
| `run_charge_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_run_charges.id', ondelete='RESTRICT'), nullable=False)` | — |
| `run_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_runs.id', ondelete='SET NULL'), nullable=True)` | — |
| `window_key` | `Mapped[str]` | `mapped_column(String(60), nullable=False)` | — |
| `used_before` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False)` | — |
| `used_after` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False)` | — |
| `run_hours` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False)` | — |
| `sample` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierWeightSample (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/supplier_capacity_service.py"]
    n4["SupplierRunService._weight_sample (backend/app/services/supplier_run_service.py)"]
    n5["backend/tests/test_supplier_run_charges.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/models_supplier_quota.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/supplier_capacity_service.md"
    click n4 "../modules/supplier_run_service.md"
    click n5 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `catalog_entry_id`, `created_at`, `id`, `run_charge_id`, `run_hours`, `run_id`, `sample`, `used_after`, `used_before`, `window_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `supplier_capacity_service` | import | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `SupplierRunService._weight_sample` | call | [supplier_run_service](../modules/supplier_run_service.md) | 1 |
| `test_supplier_run_charges` | import | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | — |
