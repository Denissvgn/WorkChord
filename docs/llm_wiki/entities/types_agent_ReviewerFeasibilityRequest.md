# ReviewerFeasibilityRequest

**Location:** `frontend/src/types/agent.ts:624`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `ReviewerFeasibilityRequest` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `expected_task_version` | `number` | Yes | — | — |
| `executor_actor_id` | `number` | Yes | — | — |
| `executor_binding_id` | `number` | Yes | — | — |
| `reviewer_profile_id` | `number` | Yes | — | — |
| `reviewer_binding_id` | `number` | Yes | — | — |
| `assessment_id` | `number` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReviewerFeasibilityRequest (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/agent/useReviewerFeasibility.ts"]
    n2["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/useReviewerFeasibility.md"
    click n2 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `assessment_id`, `executor_actor_id`, `executor_binding_id`, `expected_task_version`, `reviewer_binding_id`, `reviewer_profile_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useReviewerFeasibility` | import | [useReviewerFeasibility](../modules/useReviewerFeasibility.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
