# AgentTeamStartingPoints

**Location:** `backend/app/schemas/agent_team_setup.py:934`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamStartingPoints` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `existing_actors_only` | `bool` | `existing_actors_only` | No | No | `False` | — | — | — |
| `current` | `dict[str, Any] \| None` | `current` | Yes | Yes | — | — | — | — |
| `template` | `dict[str, Any]` | `template` | Yes | No | — | — | — | — |
| `topology_revision` | `int` | `topology_revision` | Yes | No | — | ge=0 | — | — |
| `role_packages` | `tuple[AgentTeamRolePackage, ...]` | `role_packages` | Yes | No | — | — | — | — |
| `archive_cleanup` | `AgentTeamArchiveCleanup \| None` | `archive_cleanup` | Yes | Yes | — | — | — | — |
| `reserved_actor_keys` | `tuple[str, ...]` | `reserved_actor_keys` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamStartingPoints (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["get_agent_team_starting_points (backend/app/routers/agent.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `archive_cleanup`, `current`, `existing_actors_only`, `reserved_actor_keys`, `role_packages`, `template`, `topology_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_agent_team_starting_points` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
