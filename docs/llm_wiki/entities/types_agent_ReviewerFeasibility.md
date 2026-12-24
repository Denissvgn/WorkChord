# ReviewerFeasibility

**Location:** `frontend/src/types/agent.ts:632`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `ReviewerFeasibility` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `status` | `'eligible' \| 'blocked' \| 'insufficient'` | Yes | — | — |
| `task_id` | `number` | Yes | — | — |
| `task_version` | `number` | Yes | — | — |
| `assessment_id` | `number \| null` | Yes | — | — |
| `executor_actor_id` | `number` | Yes | — | — |
| `executor_binding_id` | `number` | Yes | — | — |
| `reviewer_profile_id` | `number` | Yes | — | — |
| `reviewer_actor_id` | `number \| null` | Yes | — | — |
| `reviewer_binding_id` | `number` | Yes | — | — |
| `required_skill_levels` | `Record<string, number>` | Yes | — | — |
| `observed_skill_levels` | `Record<string, number>` | Yes | — | — |
| `blocker_codes` | `string[]` | Yes | — | — |
| `responsible_role` | `'pm' \| 'operator' \| 'reviewer'` | Yes | — | — |
| `next_step` | `string` | Yes | — | — |
| `next_step_code` | `'verify' \| 'assessment' \| 'skills' \| 'independence' \| 'runtime' \| 'refresh'` | Yes | — | — |
| `revisions` | `Record<string, string>` | Yes | — | — |
| `different_publisher_required` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReviewerFeasibility (frontend/src/types/agent.ts)"]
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
| [types_agent](../modules/types_agent.md) | 0 | `assessment_id`, `blocker_codes`, `different_publisher_required`, `executor_actor_id`, `executor_binding_id`, `next_step`, `next_step_code`, `observed_skill_levels`, `required_skill_levels`, `responsible_role`, `reviewer_actor_id`, `reviewer_binding_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useReviewerFeasibility` | import | [useReviewerFeasibility](../modules/useReviewerFeasibility.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
