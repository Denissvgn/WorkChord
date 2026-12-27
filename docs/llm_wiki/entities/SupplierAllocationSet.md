# SupplierAllocationSet

**Location:** `backend/app/schemas/supplier_quota.py:143`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

An API agent's share of the account's month total, in the account currency; raising it needs a reason.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `amount` | `Amount` | `amount` | Yes | No | — | — | — | — |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAllocationSet (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["remove_supplier_allocation (backend/app/routers/supplier_accounts.py)"]
    n3["set_supplier_allocation (backend/app/routers/supplier_accounts.py)"]
    n4["test_an_api_budget_and_local_work_follow_their_own_rules (backend/tests/test_iteration_wake_server.py)"]
    n5["test_two_adapters_share_one_reading_and_missing_exhausted_and_inapplicable_differ (backend/tests/test_quota_observation.py)"]
    n6["test_api_weight_from_settled_reports_and_worked_example_b (backend/tests/test_supplier_capacity.py)"]
    n7["_allocate (backend/tests/test_supplier_cost_limits.py)"]
    n8["test_only_a_person_with_admin_authority_sets_totals_and_allocations_and_each_change_is_audited (backend/tests/test_supplier_cost_limits.py)"]
    n9["_api_account (backend/tests/test_supplier_run_charges.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/test_iteration_wake_server.md"
    click n5 "../modules/test_quota_observation.md"
    click n6 "../modules/test_supplier_capacity.md"
    click n7 "../modules/test_supplier_cost_limits.md"
    click n8 "../modules/test_supplier_cost_limits.md"
    click n9 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `amount`, `expected_revision`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `remove_supplier_allocation` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `set_supplier_allocation` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `test_an_api_budget_and_local_work_follow_their_own_rules` | call | [test_iteration_wake_server](../modules/test_iteration_wake_server.md) | 1 |
| `test_two_adapters_share_one_reading_and_missing_exhausted_and_inapplicable_differ` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
| `test_api_weight_from_settled_reports_and_worked_example_b` | call | [test_supplier_capacity](../modules/test_supplier_capacity.md) | 2 |
| `_allocate` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `test_only_a_person_with_admin_authority_sets_totals_and_allocations_and_each_change_is_audited` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `_api_account` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
