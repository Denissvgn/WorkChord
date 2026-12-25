# SupplierModelSettingUpdate

**Location:** `backend/app/schemas/supplier_quota.py:499`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

Set or clear a model's person weight and target; a field left out keeps its value, null clears it.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `require_change` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | ge=1 | — | — |
| `person_weight` | `Optional[PositiveAmount]` | `person_weight` | No | Yes | `None` | — | — | — |
| `default_target_utilization_percent` | `Optional[Percent]` | `default_target_utilization_percent` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `require_change` | `() -> 'SupplierModelSettingUpdate'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierModelSettingUpdate (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["set_supplier_model (backend/app/routers/supplier_accounts.py)"]
    n3["SupplierModelSettingUpdate.require_change (backend/app/schemas/supplier_quota.py)"]
    n4["SupplierCapacityService.set_model (backend/app/services/supplier_capacity_service.py)"]
    n5["_planned_agent (backend/tests/test_quota_observation.py)"]
    n6["_set (backend/tests/test_supplier_capacity.py)"]
    n7["test_missing_account_weight_or_local_model_reads_unknown_or_learning (backend/tests/test_supplier_capacity.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/schemas_supplier_quota.md"
    click n4 "../modules/supplier_capacity_service.md"
    click n5 "../modules/test_quota_observation.md"
    click n6 "../modules/test_supplier_capacity.md"
    click n7 "../modules/test_supplier_capacity.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 1 | `default_target_utilization_percent`, `expected_revision`, `person_weight`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `set_supplier_model` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierModelSettingUpdate.require_change` | type_reference | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | — |
| `SupplierCapacityService.set_model` | type_reference | [supplier_capacity_service](../modules/supplier_capacity_service.md) | — |
| `_planned_agent` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
| `_set` | call | [test_supplier_capacity](../modules/test_supplier_capacity.md) | 1 |
| `test_missing_account_weight_or_local_model_reads_unknown_or_learning` | call | [test_supplier_capacity](../modules/test_supplier_capacity.md) | 1 |
