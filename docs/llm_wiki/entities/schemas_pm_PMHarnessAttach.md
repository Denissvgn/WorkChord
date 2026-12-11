# PMHarnessAttach

**Location:** `backend/app/schemas/pm.py:14`
**Kind:** Pydantic model
**Bases:** `StrictContractModel`
**Module:** [schemas_pm](../modules/schemas_pm.md)

## Description

_Auto-generated from `PMHarnessAttach` in `backend/app/schemas/pm.py`._

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_secret_free` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `label` | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]` | `label` | Yes | No | — | StringConstraints(strip_whitespace=True, min_length=1, max_length=120) | — | — |
| `kind` | `str` | `kind` | Yes | No | — | pattern='^[a-z0-9][a-z0-9._-]{0,29}$' | — | — |
| `runtime_ref` | `str` | `runtime_ref` | Yes | No | — | pattern='^runtime://[A-Za-z0-9._/-]{1,1014}$' | — | — |
| `model_binding_key` | `str` | `model_binding_key` | Yes | No | — | max_length=120; min_length=1 | — | — |
| `supplier_account_id` | `int \| None` | `supplier_account_id` | Yes | Yes | — | ge=1 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_secret_free` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessAttach (backend/app/schemas/pm.py)"]
    n1["StrictContractModel (backend/app/autonomy/canonical.py)"]
    n2["attach_actor_pm_harness (backend/app/routers/agent.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_pm.md"
    click n1 "../modules/autonomy_canonical.md"
    click n2 "../modules/routers_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_pm](../modules/schemas_pm.md) | 1 | `kind`, `label`, `model_binding_key`, `runtime_ref`, `supplier_account_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrictContractModel` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `attach_actor_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
