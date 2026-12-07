# SupplierLimitNotice

**Location:** `backend/app/models/supplier_quota.py:393`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

One notice per window instance and limit reached, naming whom it was sent to.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `window_state_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_quota_window_states.id', ondelete='RESTRICT'), nullable=False)` | — |
| `limit_kind` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `limit_ref` | `Mapped[str]` | `mapped_column(String(80), nullable=False)` | — |
| `actor_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='SET NULL'), nullable=True)` | — |
| `details` | `Mapped[dict[str, Any]]` | `mapped_column(JSON, nullable=False, default=dict)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierLimitNotice (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["_public_notice (backend/app/services/supplier_limit_service.py)"]
    n4["SupplierLimitService._notice (backend/app/services/supplier_limit_service.py)"]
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
    click n4 "../modules/supplier_limit_service.md"
    click n5 "../modules/test_supplier_cost_limits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `actor_id`, `created_at`, `details`, `id`, `limit_kind`, `limit_ref`, `window_state_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `_public_notice` | type_reference | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `SupplierLimitService._notice` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 1 |
| `SupplierLimitService._notice` | type_reference | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `test_supplier_cost_limits` | import | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | — |
