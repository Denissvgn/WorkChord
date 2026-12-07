# AgentMergeCloseResponse

**Location:** `backend/app/schemas/agent.py:1392`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

_Auto-generated from `AgentMergeCloseResponse` in `backend/app/schemas/agent.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `review_assignment` | `AgentTaskAssignmentResponse` | `review_assignment` | Yes | No | — | — | — | — |
| `task` | `TaskResponse` | `task` | Yes | No | — | — | — | — |
| `merge_approval` | `AgentMergeApprovalReceipt` | `merge_approval` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentMergeCloseResponse (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["close_my_review_after_merge (backend/app/routers/agent.py)"]
    n3["AgentWorkService.close_after_merge (backend/app/services/agent_work_service.py)"]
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
| [schemas_agent](../modules/schemas_agent.md) | 0 | `merge_approval`, `review_assignment`, `task` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `close_my_review_after_merge` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.close_after_merge` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.close_after_merge` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
