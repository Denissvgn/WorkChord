# SupplierWindowResponse

**Location:** `backend/app/schemas/supplier_quota.py:254`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierWindowResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `key` | `str` | `key` | Yes | No | — | — | — | — |
| `applies_to` | `list[str]` | `applies_to` | Yes | No | — | — | — | — |
| `limit` | `Optional[Decimal]` | `limit` | Yes | Yes | — | — | — | — |
| `revision` | `int` | `revision` | Yes | No | — | — | — | — |
| `state` | `Optional[SupplierWindowStateResponse]` | `state` | Yes | Yes | — | — | — | — |
| `observation` | `Optional[QuotaObservation]` | `observation` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierWindowResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `applies_to`, `key`, `limit`, `observation`, `revision`, `state` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
