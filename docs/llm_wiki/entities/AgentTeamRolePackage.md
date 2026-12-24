# AgentTeamRolePackage

**Location:** `backend/app/schemas/agent_team_setup.py:983`
**Kind:** Pydantic model
**Bases:** `AgentTeamSkillPackage`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamRolePackage` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `role` | `Literal['pm', 'worker', 'verifier']` | `role` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRolePackage (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSkillPackage (backend/app/schemas/agent_team_setup.py)"]
    n0 --> n1
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSkillPackage` | [agent_team_setup](../modules/agent_team_setup.md) |
