# SupplierAccountMerge

**Location:** `backend/app/schemas/supplier_quota.py:203`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierAccountMerge` in `backend/app/schemas/supplier_quota.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `source_account_id` | `int` | `source_account_id` | Yes | No | — | gt=0 | — | — |
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | ge=1 | — | — |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAccountMerge (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["merge_supplier_accounts (backend/app/routers/supplier_accounts.py)"]
    n3["SupplierQuotaService.merge_accounts (backend/app/services/supplier_quota_service.py)"]
    n4["test_a_merge_gives_the_moved_agent_the_observation_of_the_kept_account (backend/tests/test_quota_observation.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_quota_service.md"
    click n4 "../modules/test_quota_observation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `expected_revision`, `reason`, `source_account_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `merge_supplier_accounts` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierQuotaService.merge_accounts` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `test_a_merge_gives_the_moved_agent_the_observation_of_the_kept_account` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
