# AgentTeamRemovalPreview

**Location:** `backend/app/schemas/agent_team_setup.py:1041`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupTarget`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamRemovalPreview` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `revision` | `str` | `revision` | Yes | No | — | pattern=unknown (SHA256_PATTERN) | — | — |
| `agents` | `tuple[AgentTeamRemovalAgent, ...]` | `agents` | Yes | No | — | — | — | — |
| `assignments` | `int` | `assignments` | Yes | No | — | — | — | — |
| `runs` | `int` | `runs` | Yes | No | — | — | — | — |
| `claims` | `int` | `claims` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRemovalPreview (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupTarget (backend/app/schemas/agent_team_setup.py)"]
    n2["preview_agent_team_removal (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService._observe_removal (backend/app/services/agent_team_setup_service.py)"]
    n4["AgentTeamSetupService.preview_removal (backend/app/services/agent_team_setup_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `agents`, `assignments`, `claims`, `revision`, `runs` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupTarget` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `preview_agent_team_removal` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService._observe_removal` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService._observe_removal` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.preview_removal` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
