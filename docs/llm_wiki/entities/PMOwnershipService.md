# PMOwnershipService

**Location:** `backend/app/services/pm_ownership_service.py:149`
**Kind:** Class
**Bases:** —
**Module:** [pm_ownership_service](../modules/pm_ownership_service.md)

## Description

_Auto-generated from `PMOwnershipService` in `backend/app/services/pm_ownership_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `list` | *(async)* `(topology_key)` | — | — |
| `update` | *(async)* `(topology_key, project_id, data, *, require_manager, authority)` | — | — |
| `transfer_primary` | *(async)* `(topology_key, data, *, authority)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMOwnershipService (backend/app/services/pm_ownership_service.py)"]
    n1["list_agent_team_project_owners (backend/app/routers/agent.py)"]
    n2["set_agent_team_project_owner (backend/app/routers/agent.py)"]
    n3["transfer_agent_team_primary_pm (backend/app/routers/agent.py)"]
    n4["AgentTeamSetupService.topology (backend/app/services/agent_team_setup_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/pm_ownership_service.md"
    click n1 "../modules/routers_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [pm_ownership_service](../modules/pm_ownership_service.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_agent_team_project_owners` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `set_agent_team_project_owner` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `transfer_agent_team_primary_pm` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `AgentTeamSetupService.topology` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
