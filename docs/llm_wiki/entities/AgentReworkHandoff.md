# AgentReworkHandoff

**Location:** `backend/app/schemas/agent.py:579`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Current disposition of work returned by a verifier.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `state` | `Literal['ready', 'held']` | `state` | Yes | No | — | — | — | — |
| `worker_actor_id` | `int \| None` | `worker_actor_id` | Yes | Yes | — | — | — | — |
| `owner_role` | `Literal['worker', 'pm']` | `owner_role` | Yes | No | — | — | — | — |
| `owner_actor_id` | `int \| None` | `owner_actor_id` | No | Yes | `None` | — | — | — |
| `effective_mode` | `Literal['off', 'shadow', 'enforced']` | `effective_mode` | Yes | No | — | — | — | — |
| `reason_codes` | `list[str]` | `reason_codes` | No | No | factory: `list` | — | — | — |
| `rejected_candidates` | `int \| None` | `rejected_candidates` | No | Yes | `None` | — | — | — |
| `failed_run_limit` | `int \| None` | `failed_run_limit` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentReworkHandoff (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["AgentWorkService._rework_disposition (backend/app/services/agent_work_service.py)"]
    n3["AgentWorkService.recovery_signal (backend/app/services/agent_work_service.py)"]
    n4["backend/app/services/pipeline_read_service.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/agent_work_service.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/pipeline_read_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `effective_mode`, `failed_run_limit`, `owner_actor_id`, `owner_role`, `reason_codes`, `rejected_candidates`, `state`, `worker_actor_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentWorkService._rework_disposition` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.recovery_signal` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `pipeline_read_service` | import | [pipeline_read_service](../modules/pipeline_read_service.md) | — |
