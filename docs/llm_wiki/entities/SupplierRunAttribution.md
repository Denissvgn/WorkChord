# SupplierRunAttribution

**Location:** `backend/app/schemas/supplier_quota.py:384`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

Supervisor activity across two weekly observations. No session identifiers or prompts.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `before_entry_id` | `int` | `before_entry_id` | Yes | No | — | gt=0 | — | — |
| `after_entry_id` | `int` | `after_entry_id` | Yes | No | — | gt=0 | — | — |
| `actor_id` | `int` | `actor_id` | Yes | No | — | gt=0 | — | — |
| `observed_model` | `str \| None` | `observed_model` | Yes | Yes | — | max_length=255 | — | — |
| `coverage` | `Literal['complete', 'partial', 'unknown']` | `coverage` | Yes | No | — | — | — | — |
| `worker_sessions` | `int` | `worker_sessions` | Yes | No | — | ge=0; le=100000 | — | — |
| `planner_sessions` | `int` | `planner_sessions` | Yes | No | — | ge=0; le=100000 | — | — |
| `reviewer_sessions` | `int` | `reviewer_sessions` | Yes | No | — | ge=0; le=100000 | — | — |
| `other_sessions` | `int` | `other_sessions` | Yes | No | — | ge=0; le=100000 | — | — |
| `active_seconds` | `Amount` | `active_seconds` | Yes | No | — | — | — | — |
| `waiting_seconds` | `Amount` | `waiting_seconds` | Yes | No | — | — | — | — |
| `resolution_percent` | `Percent` | `resolution_percent` | No | No | `Decimal('1')` | gt=0 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierRunAttribution (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["record_supplier_run_attribution (backend/app/routers/supplier_accounts.py)"]
    n3["SupplierRunService._session_exclusion (backend/app/services/supplier_run_service.py)"]
    n4["SupplierRunService.record_attribution (backend/app/services/supplier_run_service.py)"]
    n5["_activity (backend/tests/test_supplier_run_charges.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_run_service.md"
    click n4 "../modules/supplier_run_service.md"
    click n5 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `active_seconds`, `actor_id`, `after_entry_id`, `before_entry_id`, `coverage`, `observed_model`, `other_sessions`, `planner_sessions`, `resolution_percent`, `reviewer_sessions`, `waiting_seconds`, `worker_sessions` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_supplier_run_attribution` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierRunService._session_exclusion` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService.record_attribution` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `_activity` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
