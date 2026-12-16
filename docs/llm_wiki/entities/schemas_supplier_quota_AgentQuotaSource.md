# AgentQuotaSource

**Location:** `backend/app/schemas/supplier_quota.py:28`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

Approve a paid account, local execution, or both for a mixed runtime.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `account_id` | `int \| None` | `account_id` | No | Yes | `None` | gt=0 | — | — |
| `free_local` | `bool` | `free_local` | No | No | `False` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentQuotaSource (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["AgentQuotaRepair (backend/app/schemas/supplier_quota.py)"]
    n3["backend/app/schemas/agent.py"]
    n4["QuotaCoverageService.configure (backend/app/services/quota_coverage.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/schemas_supplier_quota.md"
    click n3 "../modules/schemas_agent.md"
    click n4 "../modules/quota_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `free_local` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `AgentQuotaRepair` | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent` | import | [schemas_agent](../modules/schemas_agent.md) | — |
| `QuotaCoverageService.configure` | type_reference | [quota_coverage](../modules/quota_coverage.md) | — |
