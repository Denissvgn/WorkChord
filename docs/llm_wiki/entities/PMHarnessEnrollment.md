# PMHarnessEnrollment

**Location:** `backend/app/schemas/pm.py:27`
**Kind:** Pydantic model
**Bases:** `StrictContractModel`
**Module:** [schemas_pm](../modules/schemas_pm.md)

## Description

_Auto-generated from `PMHarnessEnrollment` in `backend/app/schemas/pm.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `grant` | `SecretStr` | `grant` | Yes | No | — | — | — | — |
| `credential` | `SecretStr` | `credential` | Yes | No | — | — | — | — |
| `handoff_digest` | `Digest` | `handoff_digest` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessEnrollment (backend/app/schemas/pm.py)"]
    n1["StrictContractModel (backend/app/autonomy/canonical.py)"]
    n2["enroll_my_pm_harness (backend/app/routers/agent.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_pm.md"
    click n1 "../modules/autonomy_canonical.md"
    click n2 "../modules/routers_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_pm](../modules/schemas_pm.md) | 0 | `credential`, `grant`, `handoff_digest` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrictContractModel` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `enroll_my_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
