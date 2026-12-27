# SupplierQuotaLedgerEntry

**Location:** `backend/app/models/supplier_quota.py:178`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

An append-only record of one change; ``source_ref`` makes each change idempotent per account and kind.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `window_state_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('supplier_quota_window_states.id', ondelete='RESTRICT'), nullable=True, index=True)` | — |
| `kind` | `Mapped[str]` | `mapped_column(String(40), nullable=False)` | — |
| `amount` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False)` | — |
| `used_after` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `source_ref` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `run_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_runs.id', ondelete='SET NULL'), nullable=True)` | — |
| `actor_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='SET NULL'), nullable=True)` | — |
| `catalog_entry_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_model_catalog_entries.id', ondelete='SET NULL'), nullable=True)` | — |
| `estimate` | `Mapped[bool]` | `mapped_column(Boolean, nullable=False, default=False, server_default=false())` | — |
| `price_snapshot` | `Mapped[Optional[dict[str, Any]]]` | `mapped_column(JSON, nullable=True)` | — |
| `principal_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'), nullable=True)` | — |
| `reason` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `details` | `Mapped[dict[str, Any]]` | `mapped_column(JSON, nullable=False, default=dict)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaLedgerEntry (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["SupplierQuotaService._apply_measured_window (backend/app/services/supplier_quota_service.py)"]
    n4["SupplierQuotaService._entry (backend/app/services/supplier_quota_service.py)"]
    n5["_observed_at (backend/app/services/supplier_run_service.py)"]
    n6["SupplierRunService._latest_observation (backend/app/services/supplier_run_service.py)"]
    n7["SupplierRunService._replace_estimates (backend/app/services/supplier_run_service.py)"]
    n8["SupplierRunService.after_measurement (backend/app/services/supplier_run_service.py)"]
    n9["_change (backend/tests/test_projectless_agent_writes.py)"]
    n10["store (backend/tests/test_projectless_agent_writes.py)"]
    n11["test_repeated_previews_write_nothing_and_keep_the_operators_decision (backend/tests/test_quota_drift_projection.py)"]
    n12["backend/tests/test_quota_observation.py"]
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
    click n3 "../modules/supplier_quota_service.md"
    click n4 "../modules/supplier_quota_service.md"
    click n5 "../modules/supplier_run_service.md"
    click n6 "../modules/supplier_run_service.md"
    click n7 "../modules/supplier_run_service.md"
    click n8 "../modules/supplier_run_service.md"
    click n9 "../modules/test_projectless_agent_writes.md"
    click n10 "../modules/test_projectless_agent_writes.md"
    click n11 "../modules/test_quota_drift_projection.md"
    click n12 "../modules/test_quota_observation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `actor_id`, `amount`, `catalog_entry_id`, `created_at`, `details`, `estimate`, `id`, `kind`, `price_snapshot`, `principal_id`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `SupplierQuotaService._apply_measured_window` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService._entry` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService._entry` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `_observed_at` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService._latest_observation` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService._replace_estimates` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService.after_measurement` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `_change` | call | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | 1 |
| `store` | call | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | 1 |
| `test_repeated_previews_write_nothing_and_keep_the_operators_decision` | call | [test_quota_drift_projection](../modules/test_quota_drift_projection.md) | 1 |
| `test_quota_observation` | import | [test_quota_observation](../modules/test_quota_observation.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
