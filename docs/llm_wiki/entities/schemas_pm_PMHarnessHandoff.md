# PMHarnessHandoff

**Location:** `backend/app/schemas/pm.py:38`
**Kind:** Pydantic model
**Bases:** `StrictContractModel`
**Module:** [schemas_pm](../modules/schemas_pm.md)

## Description

_Auto-generated from `PMHarnessHandoff` in `backend/app/schemas/pm.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `installation_id` | `InstallationId` | `installation_id` | Yes | No | — | — | — | — |
| `handoff_digest` | `Digest` | `handoff_digest` | Yes | No | — | — | — | — |
| `credential_ref` | `str` | `credential_ref` | Yes | No | — | — | — | — |
| `credential_filename` | `str` | `credential_filename` | Yes | No | — | — | — | — |
| `expires_at` | `datetime` | `expires_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessHandoff (backend/app/schemas/pm.py)"]
    n1["StrictContractModel (backend/app/autonomy/canonical.py)"]
    n2["attach_actor_pm_harness (backend/app/routers/agent.py)"]
    n3["PMHarnessService._handoff (backend/app/services/pm_harness_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_pm.md"
    click n1 "../modules/autonomy_canonical.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/pm_harness_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_pm](../modules/schemas_pm.md) | 0 | `credential_filename`, `credential_ref`, `expires_at`, `handoff_digest`, `installation_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrictContractModel` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `attach_actor_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `PMHarnessService._handoff` | call | [pm_harness_service](../modules/pm_harness_service.md) | 1 |
