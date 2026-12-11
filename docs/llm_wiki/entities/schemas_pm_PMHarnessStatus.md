# PMHarnessStatus

**Location:** `backend/app/schemas/pm.py:60`
**Kind:** Pydantic model
**Bases:** `StrictContractModel`
**Module:** [schemas_pm](../modules/schemas_pm.md)

## Description

_Auto-generated from `PMHarnessStatus` in `backend/app/schemas/pm.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `supplier_account_id` | `int \| None` | `supplier_account_id` | Yes | Yes | — | — | — | — |
| `model_binding_keys` | `tuple[str, ...]` | `model_binding_keys` | Yes | No | — | — | — | — |
| `legacy_runtime_instance_id` | `str \| None` | `legacy_runtime_instance_id` | Yes | Yes | — | — | — | — |
| `legacy_acknowledged_at` | `datetime \| None` | `legacy_acknowledged_at` | Yes | Yes | — | — | — | — |
| `generation` | `int` | `generation` | Yes | No | — | — | — | — |
| `sessions_required` | `bool` | `sessions_required` | Yes | No | — | — | — | — |
| `active_installation_id` | `str \| None` | `active_installation_id` | Yes | Yes | — | — | — | — |
| `expires_at` | `datetime \| None` | `expires_at` | Yes | Yes | — | — | — | — |
| `installations` | `tuple[PMHarnessRead, ...]` | `installations` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessStatus (backend/app/schemas/pm.py)"]
    n1["StrictContractModel (backend/app/autonomy/canonical.py)"]
    n2["get_my_pm_harnesses (backend/app/routers/agent.py)"]
    n3["list_actor_pm_harnesses (backend/app/routers/agent.py)"]
    n4["PMHarnessService.status_for_member (backend/app/services/pm_harness_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_pm.md"
    click n1 "../modules/autonomy_canonical.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/pm_harness_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_pm](../modules/schemas_pm.md) | 0 | `active_installation_id`, `expires_at`, `generation`, `installations`, `legacy_acknowledged_at`, `legacy_runtime_instance_id`, `model_binding_keys`, `sessions_required`, `supplier_account_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrictContractModel` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_my_pm_harnesses` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `list_actor_pm_harnesses` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `PMHarnessService.status_for_member` | call | [pm_harness_service](../modules/pm_harness_service.md) | 1 |
