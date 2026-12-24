# AgentRetainedEstimateReceipt

**Location:** `backend/app/schemas/agent.py:1535`
**Kind:** Pydantic model
**Bases:** `AgentRetainedEstimate`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

_Auto-generated from `AgentRetainedEstimateReceipt` in `backend/app/schemas/agent.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `task_version` | `int` | `task_version` | Yes | No | — | — | — | — |
| `reviewed_by` | `int` | `reviewed_by` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRetainedEstimateReceipt (backend/app/schemas/agent.py)"]
    n1["AgentRetainedEstimate (backend/app/schemas/agent.py)"]
    n2["estimate_agent_retained_work_task (backend/app/routers/agent.py)"]
    n3["AgentWorkService.estimate_retained_work (backend/app/services/agent_work_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_agent.md"
    click n1 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_work_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `reviewed_by`, `task_id`, `task_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentRetainedEstimate` | [schemas_agent](../modules/schemas_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `estimate_agent_retained_work_task` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.estimate_retained_work` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.estimate_retained_work` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
