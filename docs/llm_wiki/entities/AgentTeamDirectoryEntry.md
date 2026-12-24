# AgentTeamDirectoryEntry

**Location:** `backend/app/schemas/agent_team_setup.py:1076`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupTarget`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamDirectoryEntry` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `display_name` | `str` | `display_name` | Yes | No | — | — | — | — |
| `name_revision` | `int` | `name_revision` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamDirectoryEntry (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupTarget (backend/app/schemas/agent_team_setup.py)"]
    n2["AgentTeamDirectoryTeam (backend/app/schemas/agent_team_setup.py)"]
    n3["rename_agent_team (backend/app/routers/agent.py)"]
    n4["AgentTeamSetupService._directory_entry (backend/app/services/agent_team_setup_service.py)"]
    n5["AgentTeamSetupService.rename_team (backend/app/services/agent_team_setup_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/agent_team_setup.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `display_name`, `name_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupTarget` | [agent_team_setup](../modules/agent_team_setup.md) |
| Subclass | `AgentTeamDirectoryTeam` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `rename_agent_team` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService._directory_entry` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService._directory_entry` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.rename_team` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
