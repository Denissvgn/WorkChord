# SupplierWindowUpdate

**Location:** `backend/app/schemas/supplier_quota.py:152`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierWindowUpdate` in `backend/app/schemas/supplier_quota.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | ge=1 | — | — |
| `limit` | `Optional[PositiveAmount]` | `limit` | No | Yes | `None` | — | — | — |
| `applies_to` | `Optional[CatalogKeys]` | `applies_to` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierWindowUpdate (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["update_supplier_window (backend/app/routers/supplier_accounts.py)"]
    n3["SupplierQuotaService.update_window (backend/app/services/supplier_quota_service.py)"]
    n4["World.add_window (backend/tests/support/quota_world.py)"]
    n5["test_an_api_budget_and_local_work_follow_their_own_rules (backend/tests/test_iteration_wake_server.py)"]
    n6["test_a_window_that_excludes_the_model_is_not_an_input (backend/tests/test_supplier_capacity.py)"]
    n7["test_only_a_person_with_admin_authority_sets_totals_and_allocations_and_each_change_is_audited (backend/tests/test_supplier_cost_limits.py)"]
    n8["test_window_keys_and_session_limits_are_bounded (backend/tests/test_supplier_quota.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_quota_service.md"
    click n4 "../modules/quota_world.md"
    click n5 "../modules/test_iteration_wake_server.md"
    click n6 "../modules/test_supplier_capacity.md"
    click n7 "../modules/test_supplier_cost_limits.md"
    click n8 "../modules/test_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `applies_to`, `expected_revision`, `limit`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `update_supplier_window` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierQuotaService.update_window` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `World.add_window` | call | [quota_world](../modules/quota_world.md) | 1 |
| `test_an_api_budget_and_local_work_follow_their_own_rules` | call | [test_iteration_wake_server](../modules/test_iteration_wake_server.md) | 1 |
| `test_a_window_that_excludes_the_model_is_not_an_input` | call | [test_supplier_capacity](../modules/test_supplier_capacity.md) | 1 |
| `test_only_a_person_with_admin_authority_sets_totals_and_allocations_and_each_change_is_audited` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `test_window_keys_and_session_limits_are_bounded` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 2 |
