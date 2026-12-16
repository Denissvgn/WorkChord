# AgentQuotaRepair

**Location:** `backend/app/schemas/supplier_quota.py:36`
**Kind:** Pydantic model
**Bases:** `AgentQuotaSource`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `AgentQuotaRepair` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `account_id` | `int \| None` | `account_id` | Yes | Yes | — | gt=0 | — | — |
| `free_local` | `bool` | `free_local` | Yes | No | — | — | — | — |
| `expected_revision` | `str` | `expected_revision` | Yes | No | — | max_length=64; min_length=1 | — | — |
| `reason` | `Reason` | `reason` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentQuotaRepair (backend/app/schemas/supplier_quota.py)"]
    n1["AgentQuotaSource (backend/app/schemas/supplier_quota.py)"]
    n2["repair_quota_coverage (backend/app/routers/supplier_accounts.py)"]
    n3["QuotaCoverageService.repair (backend/app/services/quota_coverage.py)"]
    n4["test_mixed_local_run_has_no_supplier_charge_after_report_or_relink (backend/tests/test_quota_coverage.py)"]
    n5["test_racing_unlink_cannot_leave_untracked_work (backend/tests/test_quota_coverage.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n1 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/quota_coverage.md"
    click n4 "../modules/test_quota_coverage.md"
    click n5 "../modules/test_quota_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `expected_revision`, `free_local`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentQuotaSource` | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `repair_quota_coverage` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `QuotaCoverageService.repair` | type_reference | [quota_coverage](../modules/quota_coverage.md) | — |
| `test_mixed_local_run_has_no_supplier_charge_after_report_or_relink` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 1 |
| `test_racing_unlink_cannot_leave_untracked_work` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 1 |
