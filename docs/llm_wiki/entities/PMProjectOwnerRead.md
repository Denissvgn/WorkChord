# PMProjectOwnerRead

**Location:** `backend/app/schemas/pm.py:84`
**Kind:** Pydantic model
**Bases:** `StrictContractModel`
**Module:** [schemas_pm](../modules/schemas_pm.md)

## Description

_Auto-generated from `PMProjectOwnerRead` in `backend/app/schemas/pm.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `project_id` | `int` | `project_id` | Yes | No | — | — | — | — |
| `actor_key` | `str \| None` | `actor_key` | Yes | Yes | — | — | — | — |
| `revision` | `int` | `revision` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMProjectOwnerRead (backend/app/schemas/pm.py)"]
    n1["StrictContractModel (backend/app/autonomy/canonical.py)"]
    n2["list_agent_team_project_owners (backend/app/routers/agent.py)"]
    n3["set_agent_team_project_owner (backend/app/routers/agent.py)"]
    n4["backend/app/schemas/agent_team_setup.py"]
    n5["PMOwnershipService.list (backend/app/services/pm_ownership_service.py)"]
    n6["PMOwnershipService.update (backend/app/services/pm_ownership_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_pm.md"
    click n1 "../modules/autonomy_canonical.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_team_setup.md"
    click n5 "../modules/pm_ownership_service.md"
    click n6 "../modules/pm_ownership_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_pm](../modules/schemas_pm.md) | 0 | `actor_key`, `project_id`, `revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrictContractModel` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_agent_team_project_owners` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `set_agent_team_project_owner` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `agent_team_setup` | import | [agent_team_setup](../modules/agent_team_setup.md) | — |
| `PMOwnershipService.list` | call | [pm_ownership_service](../modules/pm_ownership_service.md) | 1 |
| `PMOwnershipService.update` | call | [pm_ownership_service](../modules/pm_ownership_service.md) | 1 |
