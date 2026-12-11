# SupplierWindowStateResponse

**Location:** `backend/app/schemas/supplier_quota.py:167`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierWindowStateResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `starts_at` | `datetime` | `starts_at` | Yes | No | — | — | — | — |
| `resets_at` | `datetime` | `resets_at` | Yes | No | — | — | — | — |
| `used` | `Optional[Decimal]` | `used` | Yes | Yes | — | — | — | — |
| `estimated` | `Optional[Decimal]` | `estimated` | Yes | Yes | — | — | — | — |
| `reserved` | `Optional[Decimal]` | `reserved` | Yes | Yes | — | — | — | — |
| `remaining` | `Optional[Decimal]` | `remaining` | Yes | Yes | — | — | — | — |
| `used_percent` | `Decimal` | `used_percent` | Yes | No | — | — | — | — |
| `remaining_percent` | `Decimal` | `remaining_percent` | Yes | No | — | — | — | — |
| `source` | `Literal['measured', 'person', 'estimated', 'window_reset']` | `source` | Yes | No | — | — | — | — |
| `observed_at` | `Optional[datetime]` | `observed_at` | Yes | Yes | — | — | — | — |
| `age_seconds` | `Optional[int]` | `age_seconds` | Yes | Yes | — | — | — | — |
| `stale` | `bool` | `stale` | Yes | No | — | — | — | — |
| `reset_pending` | `bool` | `reset_pending` | Yes | No | — | — | — | — |
| `revision` | `Optional[int]` | `revision` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierWindowStateResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `age_seconds`, `estimated`, `observed_at`, `remaining`, `remaining_percent`, `reserved`, `reset_pending`, `resets_at`, `revision`, `source`, `stale`, `starts_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
