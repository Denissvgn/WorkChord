# AgentRecoveryReleaseResponse

**Location:** `backend/app/schemas/agent.py:1475`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Authoritative result of a release: the task stays active and unowned.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task` | `TaskResponse` | `task` | Yes | No | — | — | — | — |
| `cancelled_assignment_ids` | `list[int]` | `cancelled_assignment_ids` | No | No | factory: `list` | — | — | — |
| `cancelled_run_ids` | `list[int]` | `cancelled_run_ids` | No | No | factory: `list` | — | — | — |
| `released_claim_actor_id` | `Optional[int]` | `released_claim_actor_id` | No | Yes | `None` | — | — | — |
| `released_actor_ids` | `list[int]` | `released_actor_ids` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRecoveryReleaseResponse (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["release_agent_recovery_task (backend/app/routers/agent.py)"]
    n3["AgentWorkService.release_recovery (backend/app/services/agent_work_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_work_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `cancelled_assignment_ids`, `cancelled_run_ids`, `released_actor_ids`, `released_claim_actor_id`, `task` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `release_agent_recovery_task` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.release_recovery` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.release_recovery` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
