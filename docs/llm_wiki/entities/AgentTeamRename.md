# AgentTeamRename

**Location:** `backend/app/schemas/agent_team_setup.py:1028`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamRename` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `display_name` | `str` | `display_name` | Yes | No | — | — | — | — |
| `expected_name_revision` | `int` | `expected_name_revision` | Yes | No | — | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRename (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["rename_agent_team (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService.rename_team (backend/app/services/agent_team_setup_service.py)"]
    n4["test_named_teams_keep_their_handoffs_and_remove_only_the_reviewed_waiting_member (backend/tests/test_agent_team_setup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/test_agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `display_name`, `expected_name_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `rename_agent_team` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.rename_team` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `test_named_teams_keep_their_handoffs_and_remove_only_the_reviewed_waiting_member` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 2 |
