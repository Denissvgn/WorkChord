# SupplierLedgerEntryResponse

**Location:** `backend/app/schemas/supplier_quota.py:281`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierLedgerEntryResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `account_id` | `int` | `account_id` | Yes | No | — | — | — | — |
| `window_key` | `Optional[str]` | `window_key` | Yes | Yes | — | — | — | — |
| `window_state_id` | `Optional[int]` | `window_state_id` | Yes | Yes | — | — | — | — |
| `kind` | `str` | `kind` | Yes | No | — | — | — | — |
| `amount` | `Decimal` | `amount` | Yes | No | — | — | — | — |
| `used_after` | `Optional[Decimal]` | `used_after` | Yes | Yes | — | — | — | — |
| `source_ref` | `str` | `source_ref` | Yes | No | — | — | — | — |
| `run_id` | `Optional[int]` | `run_id` | Yes | Yes | — | — | — | — |
| `actor_id` | `Optional[int]` | `actor_id` | Yes | Yes | — | — | — | — |
| `catalog_entry_id` | `Optional[int]` | `catalog_entry_id` | Yes | Yes | — | — | — | — |
| `estimate` | `bool` | `estimate` | Yes | No | — | — | — | — |
| `price_snapshot` | `Optional[dict[str, Any]]` | `price_snapshot` | Yes | Yes | — | — | — | — |
| `principal_id` | `Optional[int]` | `principal_id` | Yes | Yes | — | — | — | — |
| `reason` | `Optional[str]` | `reason` | Yes | Yes | — | — | — | — |
| `details` | `dict[str, Any]` | `details` | Yes | No | — | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierLedgerEntryResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `actor_id`, `amount`, `catalog_entry_id`, `created_at`, `details`, `estimate`, `id`, `kind`, `price_snapshot`, `principal_id`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
