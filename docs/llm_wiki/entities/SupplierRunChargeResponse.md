# SupplierRunChargeResponse

**Location:** `backend/app/schemas/supplier_quota.py:399`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

What one run charged to its account: open while its estimate counts, provisional or settled after.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `account_id` | `int` | `account_id` | Yes | No | — | — | — | — |
| `run_id` | `Optional[int]` | `run_id` | Yes | Yes | — | — | — | — |
| `run_identity` | `str` | `run_identity` | Yes | No | — | — | — | — |
| `actor_id` | `Optional[int]` | `actor_id` | Yes | Yes | — | — | — | — |
| `catalog_key` | `Optional[str]` | `catalog_key` | Yes | Yes | — | — | — | — |
| `configured_model_alias` | `str \| None` | `configured_model_alias` | No | Yes | `None` | — | — | — |
| `effort` | `str \| None` | `effort` | No | Yes | `None` | — | — | — |
| `run_started_at` | `datetime` | `run_started_at` | Yes | No | — | — | — | — |
| `run_ended_at` | `Optional[datetime]` | `run_ended_at` | Yes | Yes | — | — | — | — |
| `state` | `Literal['open', 'provisional', 'settled']` | `state` | Yes | No | — | — | — | — |
| `basis` | `Optional[Literal['measured', 'reported_cost', 'card_estimate', 'pricing_basis', 'provisional', 'simulated']]` | `basis` | Yes | Yes | — | — | — | — |
| `flag` | `Literal['none', 'unmeasured', 'unreported', 'partial', 'unconvertible']` | `flag` | Yes | No | — | — | — | — |
| `estimate` | `bool` | `estimate` | Yes | No | — | — | — | — |
| `estimate_open` | `bool` | `estimate_open` | Yes | No | — | — | — | — |
| `expected_amount` | `Decimal` | `expected_amount` | Yes | No | — | — | — | — |
| `booked_total` | `Decimal` | `booked_total` | Yes | No | — | — | — | — |
| `last_sequence` | `Optional[int]` | `last_sequence` | Yes | Yes | — | — | — | — |
| `window_state_id` | `Optional[int]` | `window_state_id` | Yes | Yes | — | — | — | — |
| `measured_before` | `Optional[SupplierRunMeasurement]` | `measured_before` | Yes | Yes | — | — | — | — |
| `measured_after` | `Optional[SupplierRunMeasurement]` | `measured_after` | Yes | Yes | — | — | — | — |
| `weight_sample` | `Optional[SupplierWeightSampleResponse]` | `weight_sample` | Yes | Yes | — | — | — | — |
| `details` | `dict[str, Any]` | `details` | Yes | No | — | — | — | — |
| `revision` | `int` | `revision` | Yes | No | — | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `updated_at` | `datetime` | `updated_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierRunChargeResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `actor_id`, `basis`, `booked_total`, `catalog_key`, `configured_model_alias`, `created_at`, `details`, `effort`, `estimate`, `estimate_open`, `expected_amount` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
