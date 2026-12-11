# SupplierActorLink

**Location:** `backend/app/schemas/supplier_quota.py:150`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierActorLink` in `backend/app/schemas/supplier_quota.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | ge=1 | — | — |
| `expected_account_id` | `Optional[int]` | `expected_account_id` | No | Yes | `None` | gt=0 | — | Require the actor's current account to match. An explicit null requires an unassigned actor. |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierActorLink (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["link_supplier_actor (backend/app/routers/supplier_accounts.py)"]
    n3["unlink_supplier_actor (backend/app/routers/supplier_accounts.py)"]
    n4["SupplierQuotaService.link_actor (backend/app/services/supplier_quota_service.py)"]
    n5["SupplierQuotaService.unlink_actor (backend/app/services/supplier_quota_service.py)"]
    n6["_api_account (backend/tests/test_supplier_cost_limits.py)"]
    n7["test_an_agent_leaving_an_account_gives_its_allocation_back (backend/tests/test_supplier_cost_limits.py)"]
    n8["_linked_api_account (backend/tests/test_supplier_quota.py)"]
    n9["_subscription_account (backend/tests/test_supplier_quota.py)"]
    n10["_api_account (backend/tests/test_supplier_run_charges.py)"]
    n11["test_moving_a_subscription_agent_keeps_running_estimates_on_the_original_account (backend/tests/test_supplier_run_charges.py)"]
    n12["test_same_provider_api_accounts_keep_their_run_charges_after_a_move (backend/tests/test_supplier_run_charges.py)"]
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
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/supplier_quota_service.md"
    click n5 "../modules/supplier_quota_service.md"
    click n6 "../modules/test_supplier_cost_limits.md"
    click n7 "../modules/test_supplier_cost_limits.md"
    click n8 "../modules/test_supplier_quota.md"
    click n9 "../modules/test_supplier_quota.md"
    click n10 "../modules/test_supplier_run_charges.md"
    click n11 "../modules/test_supplier_run_charges.md"
    click n12 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `expected_account_id`, `expected_revision`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `link_supplier_actor` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `link_supplier_actor` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `unlink_supplier_actor` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `SupplierQuotaService.link_actor` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService.unlink_actor` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `_api_account` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `test_an_agent_leaving_an_account_gives_its_allocation_back` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 2 |
| `_linked_api_account` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `_subscription_account` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `_api_account` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
| `test_moving_a_subscription_agent_keeps_running_estimates_on_the_original_account` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
| `test_same_provider_api_accounts_keep_their_run_charges_after_a_move` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
