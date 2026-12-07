# AgentHeldWorkConflict

**Location:** `backend/app/services/agent_work_service.py:176`
**Kind:** Class
**Bases:** `PlanningConflict`
**Module:** [agent_work_service](../modules/agent_work_service.md)

## Description

A typed refusal that names the work an actor or task still holds.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str, **context: Any)` | — | — |
| `detail` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentHeldWorkConflict (backend/app/services/agent_work_service.py)"]
    n1["PlanningConflict (backend/app/commands.py)"]
    n2["AgentWorkService._release_actor_holdings (backend/app/services/agent_work_service.py)"]
    n3["AgentWorkService.update_actor (backend/app/services/agent_work_service.py)"]
    n4["backend/app/services/task_bulk_operation_service.py"]
    n5["TaskService._require_queued_execution_follows_assignee (backend/app/services/task_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/agent_work_service.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/agent_work_service.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/task_bulk_operation_service.md"
    click n5 "../modules/task_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_work_service](../modules/agent_work_service.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningConflict` | [commands](../modules/commands.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentWorkService._release_actor_holdings` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.update_actor` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `task_bulk_operation_service` | import | [task_bulk_operation_service](../modules/task_bulk_operation_service.md) | — |
| `TaskService._require_queued_execution_follows_assignee` | call | [task_service](../modules/task_service.md) | 1 |
