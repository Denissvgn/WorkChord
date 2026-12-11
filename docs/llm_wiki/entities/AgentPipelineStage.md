# AgentPipelineStage

**Location:** `backend/app/schemas/agent.py:616`
**Kind:** Type alias
**Bases:** —
**Module:** [schemas_agent](../modules/schemas_agent.md)
**Target:** `Literal['needs_definition', 'ready_to_assign', 'assigned_waiting', 'start_ready', 'executing', 'active_outside_run', 'verification_required', 'recovery_required']`

## Description

_Auto-generated from `AgentPipelineStage` in `backend/app/schemas/agent.py`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentPipelineStage (backend/app/schemas/agent.py)"]
    n1["backend/app/services/pipeline_read_service.py"]
    n1 --> n0
    click n0 "../modules/schemas_agent.md"
    click n1 "../modules/pipeline_read_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `pipeline_read_service` | import | [pipeline_read_service](../modules/pipeline_read_service.md) | — |
