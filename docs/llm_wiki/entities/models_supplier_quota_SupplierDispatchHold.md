# SupplierDispatchHold

**Location:** `backend/app/models/supplier_quota.py:370`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

No new work for a subscription account's agents while a weekly window is used up, until it resets.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `window_state_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_quota_window_states.id', ondelete='RESTRICT'), nullable=False)` | — |
| `reason` | `Mapped[str]` | `mapped_column(String(40), nullable=False)` | — |
| `until` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False)` | — |
| `lifted_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierDispatchHold (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["SupplierLimitService._sync_holds (backend/app/services/supplier_limit_service.py)"]
    n4["backend/tests/test_quota_observation.py"]
    n5["backend/tests/test_supplier_cost_limits.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/models_supplier_quota.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/supplier_limit_service.md"
    click n4 "../modules/test_quota_observation.md"
    click n5 "../modules/test_supplier_cost_limits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `created_at`, `id`, `lifted_at`, `reason`, `until`, `updated_at`, `window_state_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `SupplierLimitService._sync_holds` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 1 |
| `test_quota_observation` | import | [test_quota_observation](../modules/test_quota_observation.md) | — |
| `test_supplier_cost_limits` | import | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | — |
