# SupplierRunCharge

**Location:** `backend/app/models/supplier_quota.py:223`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

What one agent run charged to its supplier account, keyed by the run's identity.

A subscription run carries an estimate from its start until a measurement
after it replaces the estimate, and is linked to the measurements before
and after it. An API run carries its expected charge until its usage
report is converted and booked; corrections book only the difference.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `run_identity` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `run_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_runs.id', ondelete='SET NULL'), nullable=True, index=True)` | — |
| `actor_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='SET NULL'), nullable=True)` | — |
| `catalog_entry_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_model_catalog_entries.id', ondelete='SET NULL'), nullable=True)` | — |
| `window_state_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('supplier_quota_window_states.id', ondelete='RESTRICT'), nullable=True)` | — |
| `run_started_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False)` | — |
| `run_ended_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `expected_amount` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False, default=Decimal('0'))` | — |
| `estimate_open` | `Mapped[bool]` | `mapped_column(Boolean, nullable=False, default=True)` | — |
| `booked_total` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False, default=Decimal('0'))` | — |
| `basis` | `Mapped[Optional[str]]` | `mapped_column(String(20), nullable=True)` | — |
| `estimate` | `Mapped[bool]` | `mapped_column(Boolean, nullable=False, default=False, server_default=false())` | — |
| `flag` | `Mapped[str]` | `mapped_column(String(20), nullable=False, default='none', server_default='none')` | — |
| `last_sequence` | `Mapped[Optional[int]]` | `mapped_column(Integer, nullable=True)` | — |
| `state` | `Mapped[str]` | `mapped_column(String(20), nullable=False, default='open', server_default='open')` | — |
| `measured_before_entry_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('supplier_quota_ledger.id', ondelete='RESTRICT'), nullable=True)` | — |
| `measured_after_entry_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('supplier_quota_ledger.id', ondelete='RESTRICT'), nullable=True)` | — |
| `details` | `Mapped[dict[str, Any]]` | `mapped_column(JSON, nullable=False, default=dict)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierRunCharge (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/subscription_learning.py"]
    n4["backend/app/services/supplier_capacity_service.py"]
    n5["backend/app/services/supplier_limit_service.py"]
    n6["SupplierRunService._book (backend/app/services/supplier_run_service.py)"]
    n7["SupplierRunService._book_report (backend/app/services/supplier_run_service.py)"]
    n8["SupplierRunService._charge (backend/app/services/supplier_run_service.py)"]
    n9["SupplierRunService._ensure_charge (backend/app/services/supplier_run_service.py)"]
    n10["SupplierRunService._measurement_exclusion (backend/app/services/supplier_run_service.py)"]
    n11["backend/tests/test_quota_coverage.py"]
    n12["backend/tests/test_supplier_cost_limits.py"]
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
    click n3 "../modules/subscription_learning.md"
    click n4 "../modules/supplier_capacity_service.md"
    click n5 "../modules/supplier_limit_service.md"
    click n6 "../modules/supplier_run_service.md"
    click n7 "../modules/supplier_run_service.md"
    click n8 "../modules/supplier_run_service.md"
    click n9 "../modules/supplier_run_service.md"
    click n10 "../modules/supplier_run_service.md"
    click n11 "../modules/test_quota_coverage.md"
    click n12 "../modules/test_supplier_cost_limits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `actor_id`, `basis`, `booked_total`, `catalog_entry_id`, `created_at`, `details`, `estimate`, `estimate_open`, `expected_amount`, `flag`, `id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `subscription_learning` | import | [subscription_learning](../modules/subscription_learning.md) | — |
| `supplier_capacity_service` | import | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `supplier_limit_service` | import | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `SupplierRunService._book` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService._book_report` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService._charge` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService._ensure_charge` | call | [supplier_run_service](../modules/supplier_run_service.md) | 1 |
| `SupplierRunService._ensure_charge` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService._measurement_exclusion` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `test_quota_coverage` | import | [test_quota_coverage](../modules/test_quota_coverage.md) | — |
| `test_supplier_cost_limits` | import | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | — |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
