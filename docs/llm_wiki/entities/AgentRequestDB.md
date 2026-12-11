# AgentRequestDB

**Location:** `backend/app/routers/agent.py:304`
**Kind:** Type alias
**Bases:** —
**Module:** [routers_agent](../modules/routers_agent.md)
**Target:** `Annotated[AsyncSession, Depends(get_db, scope='function')]`

## Description

_Auto-generated from `AgentRequestDB` in `backend/app/routers/agent.py`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRequestDB (backend/app/routers/agent.py)"]
    n1["activate_my_pm_harness (backend/app/routers/agent.py)"]
    n2["attach_actor_pm_harness (backend/app/routers/agent.py)"]
    n3["enroll_my_pm_harness (backend/app/routers/agent.py)"]
    n4["get_my_pm_harnesses (backend/app/routers/agent.py)"]
    n5["list_actor_pm_harnesses (backend/app/routers/agent.py)"]
    n6["list_agent_team_project_owners (backend/app/routers/agent.py)"]
    n7["revoke_actor_pm_harness (backend/app/routers/agent.py)"]
    n8["set_agent_team_project_owner (backend/app/routers/agent.py)"]
    n9["transfer_agent_team_primary_pm (backend/app/routers/agent.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/routers_agent.md"
    click n1 "../modules/routers_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/routers_agent.md"
    click n6 "../modules/routers_agent.md"
    click n7 "../modules/routers_agent.md"
    click n8 "../modules/routers_agent.md"
    click n9 "../modules/routers_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [routers_agent](../modules/routers_agent.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `activate_my_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `attach_actor_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `enroll_my_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `get_my_pm_harnesses` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `list_actor_pm_harnesses` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `list_agent_team_project_owners` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `revoke_actor_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `set_agent_team_project_owner` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `transfer_agent_team_primary_pm` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
