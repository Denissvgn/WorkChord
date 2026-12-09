# AgentTeamSetupPermissionError

**Location:** `backend/app/services/agent_team_setup_service.py:257`
**Kind:** Class
**Bases:** `AgentPermissionError`
**Module:** [agent_team_setup_service](../modules/agent_team_setup_service.md)

## Description

A refused setup command with a stable code of its own, reported as 403.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str, **context: Any)` | — | — |
| `detail` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamSetupPermissionError (backend/app/services/agent_team_setup_service.py)"]
    n1["AgentPermissionError (backend/app/services/agent_service.py)"]
    n2["backend/app/routers/agent.py"]
    n3["AgentTeamSetupService._require_workspace_operator_role (backend/app/services/agent_team_setup_service.py)"]
    n4["AgentTeamSetupService.acknowledge_runtime_identity_change (backend/app/services/agent_team_setup_service.py)"]
    n5["backend/tests/test_agent_team_runtime_identity_settle.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/agent_team_setup_service.md"
    click n1 "../modules/agent_service.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/test_agent_team_runtime_identity_settle.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup_service](../modules/agent_team_setup_service.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentPermissionError` | [agent_service](../modules/agent_service.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent` | import | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService._require_workspace_operator_role` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.acknowledge_runtime_identity_change` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `test_agent_team_runtime_identity_settle` | import | [test_agent_team_runtime_identity_settle](../modules/test_agent_team_runtime_identity_settle.md) | — |
