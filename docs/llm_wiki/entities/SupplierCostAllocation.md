# SupplierCostAllocation

**Location:** `backend/app/models/supplier_quota.py:345`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

An API agent's share of its account's month total, set by a person; the shares never sum above the total.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `account_id` | `Mapped[int]` | `mapped_column(ForeignKey('supplier_accounts.id', ondelete='RESTRICT'), nullable=False)` | — |
| `actor_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='CASCADE'), nullable=False, index=True)` | — |
| `amount` | `Mapped[Decimal]` | `mapped_column(Amount(), nullable=False)` | — |
| `currency` | `Mapped[str]` | `mapped_column(String(3), nullable=False)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `set_by_principal_id` | `Mapped[Optional[int]]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'), nullable=True)` | — |
| `reason` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCostAllocation (backend/app/models/supplier_quota.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/quota_planning.py"]
    n4["_allocation_view (backend/app/services/supplier_limit_service.py)"]
    n5["SupplierLimitService.set_allocation (backend/app/services/supplier_limit_service.py)"]
    n6["test_a_caller_without_amounts_gets_the_projected_drift_masked (backend/tests/test_quota_drift_projection.py)"]
    n7["test_an_api_budget_has_its_billing_month_and_the_allocation_stays_an_overcommitment (backend/tests/test_quota_drift_projection.py)"]
    n8["test_planning_readers_see_hours_and_percentages_never_money (backend/tests/test_quota_planning.py)"]
    n9["backend/tests/test_supplier_cost_limits.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/models_supplier_quota.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/quota_planning.md"
    click n4 "../modules/supplier_limit_service.md"
    click n5 "../modules/supplier_limit_service.md"
    click n6 "../modules/test_quota_drift_projection.md"
    click n7 "../modules/test_quota_drift_projection.md"
    click n8 "../modules/test_quota_planning.md"
    click n9 "../modules/test_supplier_cost_limits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 0 | `account_id`, `actor_id`, `amount`, `created_at`, `currency`, `id`, `reason`, `revision`, `set_by_principal_id`, `updated_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `quota_planning` | import | [quota_planning](../modules/quota_planning.md) | — |
| `_allocation_view` | type_reference | [supplier_limit_service](../modules/supplier_limit_service.md) | — |
| `SupplierLimitService.set_allocation` | call | [supplier_limit_service](../modules/supplier_limit_service.md) | 1 |
| `test_a_caller_without_amounts_gets_the_projected_drift_masked` | call | [test_quota_drift_projection](../modules/test_quota_drift_projection.md) | 1 |
| `test_an_api_budget_has_its_billing_month_and_the_allocation_stays_an_overcommitment` | call | [test_quota_drift_projection](../modules/test_quota_drift_projection.md) | 1 |
| `test_planning_readers_see_hours_and_percentages_never_money` | call | [test_quota_planning](../modules/test_quota_planning.md) | 1 |
| `test_supplier_cost_limits` | import | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | — |
