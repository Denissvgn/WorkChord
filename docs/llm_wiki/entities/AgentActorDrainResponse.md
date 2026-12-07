# AgentActorDrainResponse

**Location:** `backend/app/schemas/agent.py:1495`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Every ownership a drain ended, by kind.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | — |
| `queue_revision` | `int` | `queue_revision` | Yes | No | — | — | — | — |
| `cancelled_assignment_ids` | `list[int]` | `cancelled_assignment_ids` | No | No | factory: `list` | — | — | — |
| `cancelled_run_ids` | `list[int]` | `cancelled_run_ids` | No | No | factory: `list` | — | — | — |
| `released_claim_task_ids` | `list[int]` | `released_claim_task_ids` | No | No | factory: `list` | — | — | — |
| `task_ids` | `list[int]` | `task_ids` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentActorDrainResponse (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["drain_agent_actor (backend/app/routers/agent.py)"]
    n3["AgentWorkService._record_drain (backend/app/services/agent_work_service.py)"]
    n4["AgentWorkService._release_actor_holdings (backend/app/services/agent_work_service.py)"]
    n5["AgentWorkService.drain_actor (backend/app/services/agent_work_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/agent_work_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `actor_id`, `cancelled_assignment_ids`, `cancelled_run_ids`, `queue_revision`, `released_claim_task_ids`, `task_ids` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drain_agent_actor` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService._record_drain` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService._release_actor_holdings` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService._release_actor_holdings` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.drain_actor` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
