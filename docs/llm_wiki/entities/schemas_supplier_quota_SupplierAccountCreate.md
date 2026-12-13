# SupplierAccountCreate

**Location:** `backend/app/schemas/supplier_quota.py:96`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierAccountCreate` in `backend/app/schemas/supplier_quota.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_kind` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `key` | `Optional[AccountKey]` | `key` | No | Yes | `None` | — | — | — |
| `name` | `str` | `name` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `provider` | `Slug` | `provider` | Yes | No | — | — | — | — |
| `harness` | `Optional[HarnessKind]` | `harness` | No | Yes | `None` | — | — | — |
| `kind` | `Literal['subscription', 'api']` | `kind` | Yes | No | — | — | — | — |
| `currency` | `Optional[Currency]` | `currency` | No | Yes | `None` | — | — | — |
| `billing_cycle_day` | `Optional[int]` | `billing_cycle_day` | No | Yes | `None` | ge=1; le=28 | — | — |
| `month_limit` | `Optional[PositiveAmount]` | `month_limit` | No | Yes | `None` | — | — | — |
| `default_target_utilization_percent` | `Optional[Percent]` | `default_target_utilization_percent` | No | Yes | `None` | — | — | — |
| `default_run_percent` | `Optional[Percent]` | `default_run_percent` | No | Yes | `None` | — | — | — |
| `default_run_charge` | `Optional[Amount]` | `default_run_charge` | No | Yes | `None` | — | — | — |
| `min_reservation` | `Optional[Amount]` | `min_reservation` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_kind` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAccountCreate (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["_seed_team (backend/app/cli/demo_workspace.py)"]
    n3["create_supplier_account (backend/app/routers/supplier_accounts.py)"]
    n4["SupplierQuotaService.create_account (backend/app/services/supplier_quota_service.py)"]
    n5["test_a_window_that_excludes_the_model_is_not_an_input (backend/tests/test_supplier_capacity.py)"]
    n6["_api_account (backend/tests/test_supplier_cost_limits.py)"]
    n7["test_an_agent_leaving_an_account_gives_its_allocation_back (backend/tests/test_supplier_cost_limits.py)"]
    n8["_linked_api_account (backend/tests/test_supplier_quota.py)"]
    n9["_subscription_account (backend/tests/test_supplier_quota.py)"]
    n10["test_measurement_validation_and_refusals (backend/tests/test_supplier_quota.py)"]
    n11["test_planning_readers_see_percentages_only (backend/tests/test_supplier_quota.py)"]
    n12["_api_account (backend/tests/test_supplier_run_charges.py)"]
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
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/supplier_quota_service.md"
    click n5 "../modules/test_supplier_capacity.md"
    click n6 "../modules/test_supplier_cost_limits.md"
    click n7 "../modules/test_supplier_cost_limits.md"
    click n8 "../modules/test_supplier_quota.md"
    click n9 "../modules/test_supplier_quota.md"
    click n10 "../modules/test_supplier_quota.md"
    click n11 "../modules/test_supplier_quota.md"
    click n12 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 1 | `billing_cycle_day`, `currency`, `default_run_charge`, `default_run_percent`, `default_target_utilization_percent`, `harness`, `key`, `kind`, `min_reservation`, `month_limit`, `name`, `provider` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `create_supplier_account` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierQuotaService.create_account` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `test_a_window_that_excludes_the_model_is_not_an_input` | call | [test_supplier_capacity](../modules/test_supplier_capacity.md) | 1 |
| `_api_account` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `test_an_agent_leaving_an_account_gives_its_allocation_back` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `_linked_api_account` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `_subscription_account` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `test_measurement_validation_and_refusals` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `test_planning_readers_see_percentages_only` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `_api_account` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
