# MeasuredWindow

**Location:** `backend/app/schemas/supplier_quota.py:25`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

One weekly window as the harness shows it: percent used and when it resets.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `key` | `WindowKey` | `key` | Yes | No | — | — | — | — |
| `used_percent` | `Percent` | `used_percent` | Yes | No | — | — | — | — |
| `resets_at` | `AwareDatetime` | `resets_at` | Yes | No | — | — | — | — |
| `applies_to` | `Optional[CatalogKeys]` | `applies_to` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MeasuredWindow (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["SupplierQuotaMeasurement.unique_windows (backend/app/schemas/supplier_quota.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `applies_to`, `key`, `resets_at`, `used_percent` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SupplierQuotaMeasurement.unique_windows` | type_reference | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | — |
