# AgentTeamWaitingRemovalPreview

**Location:** `backend/app/schemas/agent_team_setup.py:1115`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamWaitingRemovalPreview` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `revision` | `str` | `revision` | Yes | No | — | pattern=unknown (SHA256_PATTERN) | — | — |
| `agent` | `AgentTeamRemovalAgent` | `agent` | Yes | No | — | — | — | — |
| `blocker` | `Literal['connected', 'primary_pm', 'project_owner', 'held_work', 'minimum_workers'] \| None` | `blocker` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamWaitingRemovalPreview (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["preview_waiting_agent_removal (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService._observe_waiting_removal (backend/app/services/agent_team_setup_service.py)"]
    n4["AgentTeamSetupService.preview_waiting_removal (backend/app/services/agent_team_setup_service.py)"]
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
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `agent`, `blocker`, `revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `preview_waiting_agent_removal` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService._observe_waiting_removal` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService._observe_waiting_removal` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.preview_waiting_removal` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
