# PMHarnessActivation

**Location:** `backend/app/schemas/pm.py:33`
**Kind:** Pydantic model
**Bases:** `StrictContractModel`
**Module:** [schemas_pm](../modules/schemas_pm.md)

## Description

_Auto-generated from `PMHarnessActivation` in `backend/app/schemas/pm.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_generation` | `int` | `expected_generation` | Yes | No | — | ge=0 | — | — |
| `credential` | `SecretStr` | `credential` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessActivation (backend/app/schemas/pm.py)"]
    n1["StrictContractModel (backend/app/autonomy/canonical.py)"]
    n2["activate_my_pm_harness (backend/app/routers/agent.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_pm.md"
    click n1 "../modules/autonomy_canonical.md"
    click n2 "../modules/routers_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_pm](../modules/schemas_pm.md) | 0 | `credential`, `expected_generation` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrictContractModel` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `activate_my_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
