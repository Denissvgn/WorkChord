# IterationModelTarget

**Location:** `backend/app/models/supplier_quota.py:417`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

An iteration's planning target for one catalog model on one supplier account, set by a planner.

``target_utilization_percent`` is the model's share of the account's projected
quota over the iteration (the "target" of the approved planning rule). Without
a row the model's whole projected quota is its share. How much of the share the
scheduler fills is the model's default target utilization on the account.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `iteration_id` | `Mapped[int]` | `mapped_column(ForeignKey('iterations.id', ondelete='CASCADE'), nullable=False, index=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `catalog_entry_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_model_catalog_entries.id', ondelete='RESTRICT'), nullable=False)` | — |
| `target_utilization_percent` | `Mapped[Optional[Decimal]]` | `mapped_column(Amount(), nullable=True)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `set_by_principal_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'), nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationModelTarget (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/model_catalog_cleanup.py"]
    n4["IterationModelTargetService.set (backend/app/services/quota_planning.py)"]
    n5["_a2 (backend/tests/test_quota_planning.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/models_supplier_quota.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/model_catalog_cleanup.md"
    click n4 "../modules/quota_planning.md"
    click n5 "../modules/test_quota_planning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `catalog_entry_id`, `created_at`, `id`, `iteration_id`, `revision`, `set_by_principal_id`, `target_utilization_percent`, `updated_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `model_catalog_cleanup` | import | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) | — |
| `IterationModelTargetService.set` | call | [quota_planning](../modules/quota_planning.md) | 1 |
| `_a2` | call | [test_quota_planning](../modules/test_quota_planning.md) | 1 |
