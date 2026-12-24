# AgentRoutingPreviewCreate

**Location:** `frontend/src/types/agent.ts:652`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentRoutingPreviewCreate` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `focus_actor_id` | `number` | No | — | — |
| `focus_model_binding_id` | `number` | No | — | — |
| `purpose` | `AgentAssignmentPurpose` | Yes | — | — |
| `assessment_id` | `number` | Yes | — | — |
| `expected_task_version` | `number` | Yes | — | — |
| `reviewer_profile_id` | `number \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRoutingPreviewCreate (frontend/src/types/agent.ts)"]
    n1["frontend/src/services/agentService.ts"]
    n1 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `assessment_id`, `expected_task_version`, `focus_actor_id`, `focus_model_binding_id`, `purpose`, `reviewer_profile_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentService` | import | [agentService](../modules/agentService.md) | — |
