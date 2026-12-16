# BindingQuotaCoverage

**Location:** `backend/app/schemas/supplier_quota.py:43`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `BindingQuotaCoverage` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `binding_id` | `int` | `binding_id` | Yes | No | — | — | — | — |
| `catalog_key` | `str` | `catalog_key` | Yes | No | — | — | — | — |
| `configured_model_alias` | `str \| None` | `configured_model_alias` | No | Yes | `None` | — | — | — |
| `effort` | `str \| None` | `effort` | No | Yes | `None` | — | — | — |
| `local_first` | `bool` | `local_first` | Yes | No | — | — | — | — |
| `mode` | `QuotaMode \| None` | `mode` | Yes | Yes | — | — | — | — |
| `reason` | `str \| None` | `reason` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["BindingQuotaCoverage (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `binding_id`, `catalog_key`, `configured_model_alias`, `effort`, `local_first`, `mode`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
