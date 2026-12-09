# AgentActorDrain

**Location:** `backend/app/schemas/agent.py:1481`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

PM command to take every queued assignment and stale run away from one actor.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_queue_revision` | `int` | `expected_queue_revision` | Yes | No | — | ge=1 | — | — |
| `reason` | `str` | `reason` | Yes | No | — | min_length=1; max_length=unknown (MAX_AGENT_TEXT_LENGTH) | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentActorDrain (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["drain_agent_actor (backend/app/mcp_agent_tools.py)"]
    n3["drain_agent_actor (backend/app/routers/agent.py)"]
    n4["AgentWorkService._record_drain (backend/app/services/agent_work_service.py)"]
    n5["AgentWorkService._release_actor_holdings (backend/app/services/agent_work_service.py)"]
    n6["AgentWorkService.drain_actor (backend/app/services/agent_work_service.py)"]
    n7["backend/tests/test_agent_skill_routing_guidance.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/agent_work_service.md"
    click n7 "../modules/test_agent_skill_routing_guidance.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `expected_queue_revision`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `drain_agent_actor` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `drain_agent_actor` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService._record_drain` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService._release_actor_holdings` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.drain_actor` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `test_agent_skill_routing_guidance` | import | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) | — |
