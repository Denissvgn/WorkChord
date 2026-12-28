# IterationPlanningReadinessSummary

**Location:** `frontend/src/types/iteration.ts:123`
**Kind:** Interface
**Bases:** —
**Module:** [types_iteration](../modules/types_iteration.md)

## Description

_Auto-generated from `IterationPlanningReadinessSummary` in `frontend/src/types/iteration.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `quota_review` | `QuotaReview \| null` | No | — | — |
| `closure` | `IterationClosure` | No | — | — |
| `iteration_id` | `number` | Yes | — | — |
| `calendar_name` | `string \| null` | No | — | — |
| `additional_calendar_ids` | `number[]` | No | — | — |
| `missing_calendar_years` | `number[]` | No | — | — |
| `team_member_count` | `number` | Yes | — | — |
| `team_capacity_hours` | `number` | Yes | — | — |
| `planned_hours` | `number` | No | — | — |
| `assigned_hours` | `number` | No | — | — |
| `team_members_no_capacity` | `number` | Yes | — | — |
| `task_count` | `number` | Yes | — | — |
| `tasks_without_assignee` | `number` | Yes | — | — |
| `tasks_without_effort` | `number` | Yes | — | — |
| `tasks_agent_without_capacity` | `number` | No | — | — |
| `tasks_agent_definition_gaps` | `number` | No | — | — |
| `agent_definition_blockers` | `AgentDefinitionBlocker[]` | No | — | — |
| `tasks_waiting_on_owner_approval` | `number` | No | — | — |
| `owner_approval_waits` | `{ task_id: number; task_title: string; wait: OwnerApprovalWait }[]` | No | — | — |
| `team_agent_count` | `number` | No | — | — |
| `agent_rows_undispatchable` | `number` | No | — | — |
| `undispatchable_agent_rows` | `UndispatchableAgentRow[]` | No | — | — |
| `quota_utilization` | `QuotaUtilization[]` | No | — | — |
| `supplier_quota_issues` | `SupplierQuotaIssue[]` | No | — | — |
| `dispatch_team_key` | `string \| null` | No | — | — |
| `has_schedule` | `boolean` | Yes | — | — |
| `risk_count` | `number` | Yes | — | — |
| `inverted_dependencies` | <pre><code>Array&#60;&#123;&#10;        task&#95;id&#58; number&#59;&#10;        task&#95;title&#58; string&#59;&#10;        task&#95;start&#95;date&#58; string&#59;&#10;        prerequisite&#95;id&#58; number&#59;&#10;        prerequisite&#95;title&#58; string&#59;&#10;        prerequisite&#95;end&#95;date&#58; string&#59;&#10;    &#125;&#62;</code></pre> | No | — | — |
| `checkpoints` | `PlanCheckpoint[]` | No | — | — |
| `checkpoints_done` | `number` | No | — | — |
| `checkpoints_total` | `number` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationPlanningReadinessSummary (frontend/src/types/iteration.ts)"]
    n1["frontend/src/components/planning/PlanBlockersSection.test.tsx"]
    n2["frontend/src/components/planning/PlanIterationCheckpoint.tsx"]
    n3["frontend/src/features/planningMasters/planCheckpoints.test.ts"]
    n4["planCheckpointSections (frontend/src/features/planningMasters/planCheckpoints.ts)"]
    n5["readinessWithServerCounts (frontend/src/features/planningMasters/planEvidence.ts)"]
    n6["frontend/src/features/planningMasters/planProgress.test.ts"]
    n7["planProgress (frontend/src/features/planningMasters/usePlanningNavigationSummary.ts)"]
    n8["frontend/src/pages/PlanIterations.test.tsx"]
    n9["frontend/src/pages/PlanPage.test.tsx"]
    n10["frontend/src/pages/PlanPage.tsx"]
    n11["frontend/src/services/iterationService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/types_iteration.md"
    click n1 "../modules/PlanBlockersSection.test.md"
    click n2 "../modules/PlanIterationCheckpoint.md"
    click n3 "../modules/planCheckpoints.test.md"
    click n4 "../modules/planCheckpoints.md"
    click n5 "../modules/planEvidence.md"
    click n6 "../modules/planProgress.test.md"
    click n7 "../modules/usePlanningNavigationSummary.md"
    click n8 "../modules/PlanIterations.test.md"
    click n9 "../modules/PlanPage.test.md"
    click n10 "../modules/PlanPage.md"
    click n11 "../modules/iterationService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_iteration](../modules/types_iteration.md) | 0 | `additional_calendar_ids`, `agent_definition_blockers`, `agent_rows_undispatchable`, `assigned_hours`, `calendar_name`, `checkpoints`, `checkpoints_done`, `checkpoints_total`, `closure`, `dispatch_team_key`, `has_schedule`, `inverted_dependencies` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PlanBlockersSection.test` | import | [PlanBlockersSection.test](../modules/PlanBlockersSection.test.md) | — |
| `PlanIterationCheckpoint` | import | [PlanIterationCheckpoint](../modules/PlanIterationCheckpoint.md) | — |
| `planCheckpoints.test` | import | [planCheckpoints.test](../modules/planCheckpoints.test.md) | — |
| `planCheckpointSections` | type_reference | [planCheckpoints](../modules/planCheckpoints.md) | — |
| `readinessWithServerCounts` | type_reference | [planEvidence](../modules/planEvidence.md) | — |
| `planProgress.test` | import | [planProgress.test](../modules/planProgress.test.md) | — |
| `planProgress` | type_reference | [usePlanningNavigationSummary](../modules/usePlanningNavigationSummary.md) | — |
| `PlanIterations.test` | import | [PlanIterations.test](../modules/PlanIterations.test.md) | — |
| `PlanPage.test` | import | [PlanPage.test](../modules/PlanPage.test.md) | — |
| `PlanPage` | import | [PlanPage](../modules/PlanPage.md) | — |
| `iterationService` | import | [iterationService](../modules/iterationService.md) | — |
