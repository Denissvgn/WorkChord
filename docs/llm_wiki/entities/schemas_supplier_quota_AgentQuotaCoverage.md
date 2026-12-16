# AgentQuotaCoverage

**Location:** `backend/app/schemas/supplier_quota.py:53`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `AgentQuotaCoverage` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `role` | `str` | `role` | Yes | No | — | — | — | — |
| `enabled` | `bool` | `enabled` | Yes | No | — | — | — | — |
| `account_id` | `int \| None` | `account_id` | Yes | Yes | — | — | — | — |
| `free_local` | `bool` | `free_local` | Yes | No | — | — | — | — |
| `revision` | `str` | `revision` | Yes | No | — | — | — | — |
| `reason` | `str \| None` | `reason` | Yes | Yes | — | — | — | — |
| `mode` | `QuotaMode \| None` | `mode` | Yes | Yes | — | — | — | — |
| `local_runs` | `int` | `local_runs` | Yes | No | — | — | — | — |
| `local_seconds` | `int` | `local_seconds` | Yes | No | — | — | — | — |
| `bindings` | `list[BindingQuotaCoverage]` | `bindings` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentQuotaCoverage (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["quota_coverage (backend/app/routers/supplier_accounts.py)"]
    n3["repair_quota_coverage (backend/app/routers/supplier_accounts.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_accounts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `actor_id`, `bindings`, `enabled`, `free_local`, `local_runs`, `local_seconds`, `mode`, `name`, `reason`, `revision`, `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `quota_coverage` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `repair_quota_coverage` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
