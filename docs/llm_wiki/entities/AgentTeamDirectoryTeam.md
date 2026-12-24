# AgentTeamDirectoryTeam

**Location:** `backend/app/schemas/agent_team_setup.py:1086`
**Kind:** Pydantic model
**Bases:** `AgentTeamDirectoryEntry`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamDirectoryTeam` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `members` | `tuple[AgentTeamDirectoryMember, ...]` | `members` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamDirectoryTeam (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamDirectoryEntry (backend/app/schemas/agent_team_setup.py)"]
    n2["list_agent_team_setup_targets (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService.list_setup_targets (backend/app/services/agent_team_setup_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `members` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamDirectoryEntry` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_agent_team_setup_targets` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.list_setup_targets` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.list_setup_targets` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
