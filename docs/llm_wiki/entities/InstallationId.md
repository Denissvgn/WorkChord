# InstallationId

**Location:** `backend/app/schemas/pm.py:10`
**Kind:** Type alias
**Bases:** —
**Module:** [schemas_pm](../modules/schemas_pm.md)
**Target:** `Annotated[str, StringConstraints(pattern='^[a-f0-9]{32}$')]`

## Description

_Auto-generated from `InstallationId` in `backend/app/schemas/pm.py`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["InstallationId (backend/app/schemas/pm.py)"]
    n1["activate_my_pm_harness (backend/app/routers/agent.py)"]
    n2["enroll_my_pm_harness (backend/app/routers/agent.py)"]
    n3["revoke_actor_pm_harness (backend/app/routers/agent.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_pm.md"
    click n1 "../modules/routers_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_pm](../modules/schemas_pm.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `activate_my_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `enroll_my_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `revoke_actor_pm_harness` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
