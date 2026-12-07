# SupplierCapacityWindow

**Location:** `backend/app/schemas/supplier_quota.py:400`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

A window that applies to the model, with what is left of its current instance.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `key` | `str` | `key` | Yes | No | — | — | — | — |
| `applies_to` | `list[str]` | `applies_to` | Yes | No | — | — | — | — |
| `limit` | `Optional[Decimal]` | `limit` | Yes | Yes | — | — | — | — |
| `used` | `Optional[Decimal]` | `used` | Yes | Yes | — | — | — | — |
| `estimated` | `Optional[Decimal]` | `estimated` | Yes | Yes | — | — | — | — |
| `reserved` | `Optional[Decimal]` | `reserved` | Yes | Yes | — | — | — | — |
| `remaining` | `Optional[Decimal]` | `remaining` | Yes | Yes | — | — | — | — |
| `remaining_percent` | `Optional[Decimal]` | `remaining_percent` | Yes | Yes | — | — | — | — |
| `resets_at` | `Optional[datetime]` | `resets_at` | Yes | Yes | — | — | — | — |
| `source` | `Optional[str]` | `source` | Yes | Yes | — | — | — | — |
| `observed_at` | `Optional[datetime]` | `observed_at` | Yes | Yes | — | — | — | — |
| `stale` | `bool` | `stale` | Yes | No | — | — | — | — |
| `reset_pending` | `bool` | `reset_pending` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacityWindow (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `applies_to`, `estimated`, `key`, `limit`, `observed_at`, `remaining`, `remaining_percent`, `reserved`, `reset_pending`, `resets_at`, `source`, `stale` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
