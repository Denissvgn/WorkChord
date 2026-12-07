# AgentMergeClose

**Location:** `backend/app/schemas/agent.py:1384`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Close a task from the reviewer's own pending merge approval once its merge is verified.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `assignment_id` | `int` | `assignment_id` | Yes | No | — | — | — | — |
| `approval_id` | `int` | `approval_id` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentMergeClose (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["close_review_after_merge (backend/app/mcp_agent_tools.py)"]
    n3["close_my_review_after_merge (backend/app/routers/agent.py)"]
    n4["AgentWorkService.close_after_merge (backend/app/services/agent_work_service.py)"]
    n5["backend/tests/test_agent_skill_routing_guidance.py"]
    n6["backend/tests/test_runner_lifecycle.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/test_agent_skill_routing_guidance.md"
    click n6 "../modules/test_runner_lifecycle.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `approval_id`, `assignment_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `close_review_after_merge` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `close_my_review_after_merge` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.close_after_merge` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `test_agent_skill_routing_guidance` | import | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) | — |
| `test_runner_lifecycle` | import | [test_runner_lifecycle](../modules/test_runner_lifecycle.md) | — |
