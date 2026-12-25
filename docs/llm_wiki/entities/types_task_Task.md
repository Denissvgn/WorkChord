# Task

**Location:** `frontend/src/types/task.ts:183`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `Task` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `iteration_revision` | `number` | No | — | — |
| `effective_is_deferred` | `boolean` | No | — | — |
| `effective_is_optional` | `boolean` | No | — | — |
| `metric_contract_version` | `number` | No | — | — |
| `is_late_start` | `boolean` | No | — | — |
| `is_iteration_overflow` | `boolean` | No | — | — |
| `is_project_target_overflow` | `boolean` | No | — | — |
| `is_implemented` | `boolean` | No | — | — |
| `is_accepted` | `boolean` | No | — | — |
| `acceptance_unknown` | `boolean` | No | — | — |
| `owner_profile_id` | `number \| null` | No | — | — |
| `owner` | `TaskAssignee \| null` | No | — | — |
| `ownership_provenance` | `string` | No | — | — |
| `nominal_day_hours` | `number` | No | — | — |
| `estimate_provenance` | `string` | No | — | — |
| `brief` | `TaskBrief \| null` | No | — | — |
| `brief_revision` | `number` | No | — | — |
| `brief_provenance` | `string` | No | — | — |
| `legacy_description` | `string \| null` | No | — | — |
| `brief_migration_notes` | `string[]` | No | — | — |
| `progress` | `TaskProgress \| null` | No | — | — |
| `artifact_revision` | `number` | No | — | — |
| `execution_mode` | `'manual' \| 'scheduled'` | No | — | — |
| `blocked_reason` | `string \| null` | No | — | — |
| `canceled_at` | `string \| null` | No | — | — |
| `canceled_reason` | `string \| null` | No | — | — |
| `detail_context` | `TaskDetail` | No | — | — |
| `baseline_start_date` | `string \| null` | No | — | — |
| `baseline_end_date` | `string \| null` | No | — | — |
| `baseline_revision` | `number` | No | — | — |
| `baseline_provenance` | `string` | No | — | — |
| `started_at` | `string \| null` | No | — | — |
| `resolved_at` | `string \| null` | No | — | — |
| `accepted_at` | `string \| null` | No | — | — |
| `id` | `number` | Yes | — | — |
| `iteration_id` | `number \| null` | Yes | — | — |
| `project_id` | `number \| null` | No | — | — |
| `milestone_id` | `number \| null` | No | — | — |
| `parent_id` | `number \| null` | No | — | — |
| `title` | `string` | Yes | — | — |
| `description` | `string` | No | — | — |
| `priority` | `number` | Yes | — | — |
| `effort_days` | `number \| null` | Yes | — | — |
| `effort_hours` | `number \| null` | Yes | — | — |
| `project` | `TaskProject \| null` | No | — | — |
| `milestone` | `TaskMilestone \| null` | No | — | — |
| `assignee` | `TaskAssignee \| null` | No | — | — |
| `status` | `TaskStatus` | Yes | — | — |
| `displayed_state` | `TaskDisplayedState` | No | — | — |
| `successor_task_id` | `number \| null` | No | — | — |
| `successor_kind` | `'replacement' \| 'supersession' \| null` | No | — | — |
| `start_date` | `string \| null` | No | — | — |
| `end_date` | `string \| null` | No | — | — |
| `actual_start_date` | `string \| null` | No | — | — |
| `actual_end_date` | `string \| null` | No | — | — |
| `min_start_date` | `string \| null` | No | — | — |
| `max_end_date` | `string \| null` | No | — | — |
| `is_overdue` | `boolean` | Yes | — | — |
| `is_delayed` | `boolean` | Yes | — | — |
| `is_composite` | `boolean` | Yes | — | — |
| `is_optional` | `boolean` | Yes | — | — |
| `is_deferred` | `boolean` | Yes | — | — |
| `is_outside_constraints` | `boolean` | No | — | — |
| `tags` | `string[]` | Yes | — | — |
| `sort_order` | `number` | Yes | — | — |
| `external_key` | `string \| null` | No | — | — |
| `source` | `string \| null` | No | — | — |
| `source_url` | `string \| null` | No | — | — |
| `external_links` | `ExternalLink[]` | Yes | — | — |
| `request_count` | `number` | Yes | — | — |
| `agent_readiness` | `TaskAgentReadiness` | Yes | — | — |
| `owner_approval_wait` | `OwnerApprovalWait \| null` | No | — | — |
| `merge_hold` | `TaskMergeHold \| null` | No | — | — |
| `accepted_awaiting_merge` | `boolean` | No | — | — |
| `delivery_evidence` | `TaskDeliveryEvidence \| null` | No | — | — |
| `merge_approval` | `TaskMergeApprovalReceipt \| null` | No | — | — |
| `prerequisite_acceptance_flags` | `PrerequisiteAcceptanceFlag[]` | No | — | — |
| `version` | `number` | Yes | — | — |
| `claimed_by` | `TaskClaimedBy \| null` | No | — | — |
| `agent_working` | `boolean \| null` | No | — | — |
| `retained_work` | <pre><code>&#123;&#10;        run&#95;id&#58; number&#59;&#10;        kind&#58; &#39;local&#95;commit&#39; &#124; &#39;draft&#39; &#124; &#39;unclassified&#39;&#59;&#10;        evidence&#95;revision&#63;&#58; string &#124; null&#59;&#10;        remaining&#95;hours&#63;&#58; number &#124; null&#59;&#10;        estimate&#95;state&#63;&#58; &#39;current&#39; &#124; &#39;review&#95;required&#39; &#124; &#39;never&#95;reviewed&#39;&#59;&#10;        reviewed&#95;by&#63;&#58; number &#124; null&#59;&#10;        reviewed&#95;at&#63;&#58; string &#124; null&#59;&#10;        previous&#95;hours&#63;&#58; number &#124; null&#59;&#10;        review&#95;reason&#63;&#58; &#39;basis&#95;changed&#39; &#124; &#39;missing&#95;evidence&#39; &#124; null&#59;&#10;    &#125; &#124; null</code></pre> | No | — | — |
| `claim_expires_at` | `string \| null` | No | — | — |
| `updated_at` | `string \| null` | No | — | — |
| `children` | `Task[]` | Yes | — | — |
| `dependencies` | `number[]` | Yes | — | — |
| `routing_check` | `RoutingCheck \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Task (frontend/src/types/task.ts)"]
    n1["AgentPipelineTask (frontend/src/types/agent.ts)"]
    n2["frontend/src/components/agent/TaskRoutingPanel.test.tsx"]
    n3["TaskRoutingPanel (frontend/src/components/agent/TaskRoutingPanel.tsx)"]
    n4["frontend/src/components/agent/useReviewerFeasibility.ts"]
    n5["CapacitySection (frontend/src/components/capacity/CapacitySection.tsx)"]
    n6["frontend/src/components/capacity/QuotaReviewPanel.test.tsx"]
    n7["QuotaReviewPanel (frontend/src/components/capacity/QuotaReviewPanel.tsx)"]
    n8["TaskEditDrawer (frontend/src/components/gantt/TaskEditDrawer.tsx)"]
    n9["frontend/src/components/planning/PlanBlockersSection.tsx"]
    n10["PlanScheduleSection (frontend/src/components/planning/PlanScheduleSection.tsx)"]
    n11["PlanWorkSection (frontend/src/components/planning/PlanWorkSection.tsx)"]
    n12["ProjectTasksTab (frontend/src/components/projects/ProjectTasksTab.tsx)"]
    n13["frontend/src/components/projects/ProjectTaskTree.test.tsx"]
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
    n12 --> n0
    n13 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/types_agent.md"
    click n2 "../modules/TaskRoutingPanel.test.md"
    click n3 "../modules/TaskRoutingPanel.md"
    click n4 "../modules/useReviewerFeasibility.md"
    click n5 "../modules/CapacitySection.md"
    click n6 "../modules/QuotaReviewPanel.test.md"
    click n7 "../modules/QuotaReviewPanel.md"
    click n8 "../modules/TaskEditDrawer.md"
    click n9 "../modules/PlanBlockersSection.md"
    click n10 "../modules/PlanScheduleSection.md"
    click n11 "../modules/PlanWorkSection.md"
    click n12 "../modules/ProjectTasksTab.md"
    click n13 "../modules/ProjectTaskTree.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `acceptance_unknown`, `accepted_at`, `accepted_awaiting_merge`, `actual_end_date`, `actual_start_date`, `agent_readiness`, `agent_working`, `artifact_revision`, `assignee`, `baseline_end_date`, `baseline_provenance`, `baseline_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `AgentPipelineTask` | [types_agent](../modules/types_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskRoutingPanel.test` | import | [TaskRoutingPanel.test](../modules/TaskRoutingPanel.test.md) | — |
| `TaskRoutingPanel` | type_reference | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) | — |
| `useReviewerFeasibility` | import | [useReviewerFeasibility](../modules/useReviewerFeasibility.md) | — |
| `CapacitySection` | type_reference | [CapacitySection](../modules/CapacitySection.md) | — |
| `QuotaReviewPanel.test` | import | [QuotaReviewPanel.test](../modules/QuotaReviewPanel.test.md) | — |
| `QuotaReviewPanel` | type_reference | [QuotaReviewPanel](../modules/QuotaReviewPanel.md) | — |
| `TaskEditDrawer` | type_reference | [TaskEditDrawer](../modules/TaskEditDrawer.md) | — |
| `PlanBlockersSection` | import | [PlanBlockersSection](../modules/PlanBlockersSection.md) | — |
| `PlanScheduleSection` | type_reference | [PlanScheduleSection](../modules/PlanScheduleSection.md) | — |
| `PlanWorkSection` | type_reference | [PlanWorkSection](../modules/PlanWorkSection.md) | — |
| `ProjectTasksTab` | type_reference | [ProjectTasksTab](../modules/ProjectTasksTab.md) | — |
| `ProjectTaskTree.test` | import | [ProjectTaskTree.test](../modules/ProjectTaskTree.test.md) | — |

> References: showing 12 of 161 logical references; 149 omitted by the 12-row generated summary limit.
