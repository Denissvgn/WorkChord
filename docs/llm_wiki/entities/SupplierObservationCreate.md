# SupplierObservationCreate

**Location:** `backend/app/schemas/supplier_quota.py:115`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

A person's observation of a window: exactly one of used or remaining.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `one_amount` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `window_key` | `WindowKey` | `window_key` | Yes | No | — | — | — | — |
| `used` | `Optional[Amount]` | `used` | No | Yes | `None` | — | — | — |
| `remaining` | `Optional[SignedAmount]` | `remaining` | No | Yes | `None` | — | — | — |
| `resets_at` | `Optional[AwareDatetime]` | `resets_at` | No | Yes | `None` | — | — | — |
| `observed_at` | `Optional[AwareDatetime]` | `observed_at` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `one_amount` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierObservationCreate (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["record_supplier_observation (backend/app/routers/supplier_accounts.py)"]
    n3["SupplierQuotaService.record_observation (backend/app/services/supplier_quota_service.py)"]
    n4["test_a_person_observation_overrides_the_calculated_api_total (backend/tests/test_supplier_run_charges.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_quota_service.md"
    click n4 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 1 | `observed_at`, `reason`, `remaining`, `resets_at`, `used`, `window_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_supplier_observation` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierQuotaService.record_observation` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `test_a_person_observation_overrides_the_calculated_api_total` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
