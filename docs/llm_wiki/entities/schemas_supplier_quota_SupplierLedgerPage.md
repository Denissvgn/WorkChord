# SupplierLedgerPage

**Location:** `backend/app/schemas/supplier_quota.py:380`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierLedgerPage` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `items` | `list[SupplierLedgerEntryResponse]` | `items` | Yes | No | — | — | — | — |
| `has_more` | `bool` | `has_more` | Yes | No | — | — | — | — |
| `next_before_id` | `Optional[int]` | `next_before_id` | Yes | Yes | — | — | — | — |
| `limit` | `int` | `limit` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierLedgerPage (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["list_supplier_ledger (backend/app/routers/supplier_accounts.py)"]
    n3["backend/tests/support/quota_world.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/quota_world.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `has_more`, `items`, `limit`, `next_before_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_supplier_ledger` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `quota_world` | import | [quota_world](../modules/quota_world.md) | — |
