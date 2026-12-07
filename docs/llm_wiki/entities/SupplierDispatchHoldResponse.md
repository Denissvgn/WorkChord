# SupplierDispatchHoldResponse

**Location:** `backend/app/schemas/supplier_quota.py:263`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierDispatchHoldResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `reason` | `Literal['weekly_exhausted']` | `reason` | Yes | No | — | — | — | — |
| `window_key` | `str` | `window_key` | Yes | No | — | — | — | — |
| `applies_to` | `list[str]` | `applies_to` | Yes | No | — | — | — | — |
| `used_percent` | `Decimal` | `used_percent` | Yes | No | — | — | — | — |
| `resets_at` | `datetime` | `resets_at` | Yes | No | — | — | — | — |
| `since` | `datetime` | `since` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierDispatchHoldResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `applies_to`, `id`, `reason`, `resets_at`, `since`, `used_percent`, `window_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
