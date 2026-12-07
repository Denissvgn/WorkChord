# AgentPipelineRecoveryTask

**Location:** `backend/app/schemas/agent.py:590`
**Kind:** Pydantic model
**Bases:** `TaskResponse`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Recovery stage task with the outstanding rework hold, when present.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `rework_handoff` | `AgentReworkHandoff \| None` | `rework_handoff` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentPipelineRecoveryTask (backend/app/schemas/agent.py)"]
    n1["TaskResponse (backend/app/schemas/task.py)"]
    n2["AgentService.get_pipeline (backend/app/services/agent_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_agent.md"
    click n1 "../modules/schemas_task.md"
    click n2 "../modules/agent_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `rework_handoff` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TaskResponse` | [schemas_task](../modules/schemas_task.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentService.get_pipeline` | call | [agent_service](../modules/agent_service.md) | 2 |
