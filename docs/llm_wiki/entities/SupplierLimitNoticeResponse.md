# SupplierLimitNoticeResponse

**Location:** `backend/app/schemas/supplier_quota.py:280`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierLimitNoticeResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `limit_kind` | `Literal['total', 'allocation', 'weekly']` | `limit_kind` | Yes | No | — | — | — | — |
| `limit_ref` | `str` | `limit_ref` | Yes | No | — | — | — | — |
| `actor_id` | `Optional[int]` | `actor_id` | Yes | Yes | — | — | — | — |
| `window_state_id` | `int` | `window_state_id` | Yes | No | — | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `details` | `dict[str, Any]` | `details` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierLimitNoticeResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `actor_id`, `created_at`, `details`, `id`, `limit_kind`, `limit_ref`, `window_state_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
