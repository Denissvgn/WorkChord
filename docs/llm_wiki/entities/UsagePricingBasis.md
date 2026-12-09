# UsagePricingBasis

**Location:** `backend/app/schemas/execution_usage.py:13`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_execution_usage](../modules/schemas_execution_usage.md)

## Description

_Auto-generated from `UsagePricingBasis` in `backend/app/schemas/execution_usage.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `currency` | `str` | `currency` | Yes | No | — | pattern='^[A-Z]{3}$' | — | — |
| `unit` | `str` | `unit` | Yes | No | — | max_length=64; min_length=1; pattern='^[a-z][a-z0-9_]*$' | — | — |
| `price_amount` | `Money` | `price_amount` | Yes | No | — | — | — | — |
| `price_quantity` | `Decimal` | `price_quantity` | Yes | No | — | allow_inf_nan=False; decimal_places=6; gt=0; max_digits=18 | — | — |
| `version` | `str` | `version` | Yes | No | — | max_length=128; min_length=1 | — | — |
| `source` | `str` | `source` | Yes | No | — | max_length=500; min_length=1 | — | — |
| `quoted_at` | `AwareDatetime` | `quoted_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["UsagePricingBasis (backend/app/schemas/execution_usage.py)"]
    n1["BaseModel"]
    n2["usage (backend/tests/test_execution_usage.py)"]
    n3["test_api_work_stops_at_the_allocation_and_the_total_and_names_the_amounts (backend/tests/test_supplier_cost_limits.py)"]
    n4["test_a_run_after_the_card_price_ends_is_not_charged_at_it (backend/tests/test_supplier_run_charges.py)"]
    n5["test_unreported_unconvertible_partial_and_simulated_api_runs (backend/tests/test_supplier_run_charges.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_execution_usage.md"
    click n2 "../modules/test_execution_usage.md"
    click n3 "../modules/test_supplier_cost_limits.md"
    click n4 "../modules/test_supplier_run_charges.md"
    click n5 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_execution_usage](../modules/schemas_execution_usage.md) | 0 | `currency`, `price_amount`, `price_quantity`, `quoted_at`, `source`, `unit`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `usage` | call | [test_execution_usage](../modules/test_execution_usage.md) | 1 |
| `test_api_work_stops_at_the_allocation_and_the_total_and_names_the_amounts` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `test_a_run_after_the_card_price_ends_is_not_charged_at_it` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
| `test_unreported_unconvertible_partial_and_simulated_api_runs` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
