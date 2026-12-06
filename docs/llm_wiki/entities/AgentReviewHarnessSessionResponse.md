# AgentReviewHarnessSessionResponse

**Location:** `backend/app/schemas/agent.py:1316`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

The sessions declared for one verification assignment, after a declaration.

``recorded`` is false when the pair was already declared; the order is unchanged.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `assignment_id` | `int` | `assignment_id` | Yes | No | — | — | — | — |
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `recorded` | `bool` | `recorded` | Yes | No | — | — | — | — |
| `harness` | `AgentHarnessSession` | `harness` | Yes | No | — | — | — | — |
| `harness_sessions` | `list[AgentHarnessSession]` | `harness_sessions` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentReviewHarnessSessionResponse (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["declare_my_review_harness_session (backend/app/routers/agent.py)"]
    n3["AgentWorkService.declare_review_harness_session (backend/app/services/agent_work_service.py)"]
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
| [schemas_agent](../modules/schemas_agent.md) | 0 | `assignment_id`, `harness`, `harness_sessions`, `recorded`, `task_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `declare_my_review_harness_session` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.declare_review_harness_session` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.declare_review_harness_session` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
