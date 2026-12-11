# NotFoundError

**Location:** `backend/app/utils/not_found.py:4`
**Kind:** Class
**Bases:** `LookupError`, `ValueError`
**Module:** [not_found](../modules/not_found.md)

## Description

A record that was asked for is missing or the caller cannot see it.

It is a ``ValueError`` as well as a ``LookupError``, so every handler that caught the
plain ``ValueError`` it replaces still catches it and answers with the same status.
Transports that tell a missing record from an invalid value (the MCP layer) look at
the type, never at the message.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NotFoundError (backend/app/utils/not_found.py)"]
    n1["LookupError"]
    n2["ValueError"]
    n3["lock_backlog_project (backend/app/commands.py)"]
    n4["lock_iterations (backend/app/commands.py)"]
    n5["update_agent_actor (backend/app/routers/agent.py)"]
    n6["backend/app/routers/snapshots.py"]
    n7["backend/app/routers/task_domain.py"]
    n8["AgentService.create_actor (backend/app/services/agent_service.py)"]
    n9["AgentTeamSetupService._observe_waiting_removal (backend/app/services/agent_team_setup_service.py)"]
    n10["AgentTeamSetupService.preview_removal (backend/app/services/agent_team_setup_service.py)"]
    n11["AgentTeamSetupService.preview_waiting_removal (backend/app/services/agent_team_setup_service.py)"]
    n12["AgentTeamSetupService.remove_waiting_member (backend/app/services/agent_team_setup_service.py)"]
    n13["AgentTeamSetupService.rename_team (backend/app/services/agent_team_setup_service.py)"]
    n14["AgentWorkService._terminal_work (backend/app/services/agent_work_service.py)"]
    n0 --> n1
    n0 --> n2
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    n14 --> n0
    click n0 "../modules/not_found.md"
    click n3 "../modules/commands.md"
    click n4 "../modules/commands.md"
    click n5 "../modules/routers_agent.md"
    click n6 "../modules/snapshots.md"
    click n7 "../modules/routers_task_domain.md"
    click n8 "../modules/agent_service.md"
    click n9 "../modules/agent_team_setup_service.md"
    click n10 "../modules/agent_team_setup_service.md"
    click n11 "../modules/agent_team_setup_service.md"
    click n12 "../modules/agent_team_setup_service.md"
    click n13 "../modules/agent_team_setup_service.md"
    click n14 "../modules/agent_work_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [not_found](../modules/not_found.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `LookupError` | — |
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `lock_backlog_project` | call | [commands](../modules/commands.md) | 1 |
| `lock_iterations` | call | [commands](../modules/commands.md) | 1 |
| `update_agent_actor` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `snapshots` | import | [snapshots](../modules/snapshots.md) | — |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `AgentService.create_actor` | call | [agent_service](../modules/agent_service.md) | 1 |
| `AgentTeamSetupService._observe_waiting_removal` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.preview_removal` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.preview_waiting_removal` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.remove_waiting_member` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.rename_team` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentWorkService._terminal_work` | call | [agent_work_service](../modules/agent_work_service.md) | 2 |

> References: showing 12 of 78 logical references; 66 omitted by the 12-row generated summary limit.
