# PMHarnessRead

**Location:** `backend/app/schemas/pm.py:46`
**Kind:** Pydantic model
**Bases:** `StrictContractModel`
**Module:** [schemas_pm](../modules/schemas_pm.md)

## Description

_Auto-generated from `PMHarnessRead` in `backend/app/schemas/pm.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `str` | `id` | Yes | No | — | — | — | — |
| `label` | `str` | `label` | Yes | No | — | — | — | — |
| `kind` | `str` | `kind` | Yes | No | — | — | — | — |
| `runtime_ref` | `str` | `runtime_ref` | Yes | No | — | — | — | — |
| `model_binding_key` | `str` | `model_binding_key` | Yes | No | — | — | — | — |
| `supplier_account_id` | `int \| None` | `supplier_account_id` | Yes | Yes | — | — | — | — |
| `acknowledged_at` | `datetime \| None` | `acknowledged_at` | Yes | Yes | — | — | — | — |
| `last_seen_at` | `datetime \| None` | `last_seen_at` | Yes | Yes | — | — | — | — |
| `revoked_at` | `datetime \| None` | `revoked_at` | Yes | Yes | — | — | — | — |
| `grant_expires_at` | `datetime` | `grant_expires_at` | Yes | No | — | — | — | — |
| `current` | `bool` | `current` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessRead (backend/app/schemas/pm.py)"]
    n1["StrictContractModel (backend/app/autonomy/canonical.py)"]
    n2["enroll_my_pm_harness (backend/app/routers/agent.py)"]
    n3["backend/app/services/pm_harness_service.py"]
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
| [schemas_pm](../modules/schemas_pm.md) | 0 | `acknowledged_at`, `current`, `grant_expires_at`, `id`, `kind`, `label`, `last_seen_at`, `model_binding_key`, `revoked_at`, `runtime_ref`, `supplier_account_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrictContractModel` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `enroll_my_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `pm_harness_service` | import | [pm_harness_service](../modules/pm_harness_service.md) | — |
