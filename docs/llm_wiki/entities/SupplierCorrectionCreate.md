# SupplierCorrectionCreate

**Location:** `backend/app/schemas/supplier_quota.py:178`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierCorrectionCreate` in `backend/app/schemas/supplier_quota.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `nonzero` | field | amount | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `window_key` | `WindowKey` | `window_key` | Yes | No | — | — | — | — |
| `amount` | `SignedAmount` | `amount` | Yes | No | — | — | — | — |
| `reason` | `Reason` | `reason` | Yes | No | — | — | — | — |
| `run_id` | `Optional[int]` | `run_id` | No | Yes | `None` | gt=0 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `nonzero` | `(value: Decimal) -> Decimal` | `@field_validator('amount')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCorrectionCreate (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["record_supplier_correction (backend/app/routers/supplier_accounts.py)"]
    n3["SupplierQuotaService.record_correction (backend/app/services/supplier_quota_service.py)"]
    n4["test_a_corrected_use_is_not_lowered_by_a_session_window (backend/tests/test_quota_observation.py)"]
    n5["test_api_work_stops_at_the_allocation_and_the_total_and_names_the_amounts (backend/tests/test_supplier_cost_limits.py)"]
    n6["test_parallel_run_starts_of_several_agents_cannot_reserve_beyond_the_total (backend/tests/test_supplier_cost_limits.py)"]
    n7["test_a_passed_reset_reads_as_reset_and_the_next_write_materializes_it (backend/tests/test_supplier_quota.py)"]
    n8["test_a_reset_with_an_open_estimate_keeps_the_ledger_equal_to_used_plus_estimated (backend/tests/test_supplier_run_charges.py)"]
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
    click n4 "../modules/test_quota_observation.md"
    click n5 "../modules/test_supplier_cost_limits.md"
    click n6 "../modules/test_supplier_cost_limits.md"
    click n7 "../modules/test_supplier_quota.md"
    click n8 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 1 | `amount`, `reason`, `run_id`, `window_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_supplier_correction` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierQuotaService.record_correction` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `test_a_corrected_use_is_not_lowered_by_a_session_window` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
| `test_api_work_stops_at_the_allocation_and_the_total_and_names_the_amounts` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `test_parallel_run_starts_of_several_agents_cannot_reserve_beyond_the_total` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `test_a_passed_reset_reads_as_reset_and_the_next_write_materializes_it` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `test_a_reset_with_an_open_estimate_keeps_the_ledger_equal_to_used_plus_estimated` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
