# task Module

**Path:** `frontend/src/types/task.ts`

## Description

_Auto-generated from `frontend/src/types/task.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./team` | `AssigneeRecommendation` | Declaration | erased |
| `./triage` | `TriageItem` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `BriefCriterion`, `CascadeUpdateInfo`, `CriterionProgress`, `ExternalLink`, `ExternalLinkCreate`, `ExternalLinkProvider`, `ExternalLinkUpdate`, `GitHubExternalLinkCreate`, `GroundedAISuggestionResponse`, `GroundedFact`, `ManualProvenanceExecutor`, `ManualProvenanceWrite`, `ReactivationRequirement`, `ReactivationRequirementInput`, `ReactivationRequirementKind`, `RefusalNextStep`, `RootBlocker`, `RoutingCheck`, `RoutingIssue`, `RoutingReviewer`, `RoutingRung`, `SuggestedSubtask`, `Task`, `TaskAISuggestRequest`, `TaskActionAvailability`, `TaskActions`, `TaskAgentReadiness`, `TaskAgentReadinessCriterion`, `TaskAssignee`, `TaskBatchUpdateItem`, `TaskBatchUpdateRequest`, `TaskBatchUpdateResponse`, `TaskBatchUpdateResponseItem`, `TaskBrief`, `TaskBulkAction`, `TaskBulkOperationRequest`, `TaskBulkOperationResponse`, `TaskBulkOperationResult`, `TaskBulkOutcome`, `TaskClaimedBy`, `TaskCommand`, `TaskCreate`, `TaskDetail`, `TaskDisplayedState`, `TaskFormalizeResponse`, `TaskImportDestination`, `TaskImproveDescriptionResponse`, `TaskMergeHold`, `TaskMergeRequest`, `TaskMilestone`, `TaskMoveRequest`, `TaskPostponementRecord`, `TaskPostponementResponse`, `TaskProgress`, `TaskProgressHistoryEntry`, `TaskProject`, `TaskReference`, `TaskReferencePage`, `TaskReviewRecord`, `TaskRouting`, `TaskRoutingConflictMode`, `TaskRoutingResolution`, `TaskStatus`, `TaskStatusChangeResponse`, `TaskStatusLog`, `TaskStatusStats`, `TaskTerminalState`, `TaskTextContext`, `TaskTimelineItem`, `TaskTimelineResponse`, `TaskUpdate`, `TaskVersionConflictDetail`, `TasksImportRequest`, `TasksImportResponse` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/types/task.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/types_task.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (139) |
| Outbound | `frontend` (2) |

> All 140 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TaskAssignee](../entities/types_task_TaskAssignee.md) | Interface | 4 | — | — |
| [TaskClaimedBy](../entities/types_task_TaskClaimedBy.md) | Interface | 11 | — | — |
| [TaskProject](../entities/types_task_TaskProject.md) | Interface | 17 | — | — |
| [TaskMilestone](../entities/types_task_TaskMilestone.md) | Interface | 24 | — | — |
| [TaskAgentReadinessCriterion](../entities/types_task_TaskAgentReadinessCriterion.md) | Interface | 32 | — | — |
| [TaskAgentReadiness](../entities/types_task_TaskAgentReadiness.md) | Interface | 39 | — | — |
| [ExternalLink](../entities/types_task_ExternalLink.md) | Interface | 58 | — | — |
| [ExternalLinkCreate](../entities/types_task_ExternalLinkCreate.md) | Interface | 73 | — | — |
| [GitHubExternalLinkCreate](../entities/types_task_GitHubExternalLinkCreate.md) | Interface | 82 | — | — |
| [ExternalLinkUpdate](../entities/types_task_ExternalLinkUpdate.md) | Interface | 86 | — | — |
| [TaskMergeHold](../entities/TaskMergeHold.md) | Interface | 96 | — | Why Implemented work waits for its delivery pull request before it can be accepted. |
| [Task](../entities/types_task_Task.md) | Interface | 104 | — | — |
| [TaskCreate](../entities/types_task_TaskCreate.md) | Interface | 194 | — | — |
| [TaskUpdate](../entities/types_task_TaskUpdate.md) | Interface | 221 | `Partial<TaskCreate>` | — |
| [TaskMoveRequest](../entities/types_task_TaskMoveRequest.md) | Interface | 229 | — | — |
| [TaskVersionConflictDetail](../entities/TaskVersionConflictDetail.md) | Interface | 236 | — | — |
| [SuggestedSubtask](../entities/types_task_SuggestedSubtask.md) | Interface | 243 | — | — |
| [TaskFormalizeResponse](../entities/TaskFormalizeResponse.md) | Interface | 248 | — | — |
| [TaskImproveDescriptionResponse](../entities/TaskImproveDescriptionResponse.md) | Interface | 257 | — | — |
| [GroundedFact](../entities/types_task_GroundedFact.md) | Interface | 262 | — | — |
| [TaskAISuggestRequest](../entities/types_task_TaskAISuggestRequest.md) | Interface | 267 | — | — |
| [GroundedAISuggestionResponse](../entities/types_task_GroundedAISuggestionResponse.md) | Interface | 292 | — | — |
| [TasksImportRequest](../entities/types_task_TasksImportRequest.md) | Interface | 312 | — | — |
| [TaskTextContext](../entities/types_task_TaskTextContext.md) | Interface | 318 | — | — |
| [TasksImportResponse](../entities/types_task_TasksImportResponse.md) | Interface | 324 | — | — |
| [TaskMergeRequest](../entities/TaskMergeRequest.md) | Interface | 332 | — | — |
| [TaskBulkOperationRequest](../entities/types_task_TaskBulkOperationRequest.md) | Interface | 356 | — | — |
| [TaskBulkOperationResult](../entities/types_task_TaskBulkOperationResult.md) | Interface | 365 | — | — |
| [TaskBulkOperationResponse](../entities/types_task_TaskBulkOperationResponse.md) | Interface | 376 | — | — |
| [CascadeUpdateInfo](../entities/types_task_CascadeUpdateInfo.md) | Interface | 386 | — | — |
| [TaskStatusChangeResponse](../entities/types_task_TaskStatusChangeResponse.md) | Interface | 395 | — | — |
| [TaskStatusLog](../entities/types_task_TaskStatusLog.md) | Interface | 401 | — | — |
| [TaskStatusStats](../entities/types_task_TaskStatusStats.md) | Interface | 413 | — | — |
| [TaskTimelineItem](../entities/types_task_TaskTimelineItem.md) | Interface | 419 | — | — |
| [TaskTimelineResponse](../entities/types_task_TaskTimelineResponse.md) | Interface | 430 | — | — |
| [TaskBatchUpdateItem](../entities/types_task_TaskBatchUpdateItem.md) | Interface | 435 | — | — |
| [TaskBatchUpdateRequest](../entities/types_task_TaskBatchUpdateRequest.md) | Interface | 442 | — | — |
| [TaskBatchUpdateResponseItem](../entities/types_task_TaskBatchUpdateResponseItem.md) | Interface | 448 | — | — |
| [TaskBatchUpdateResponse](../entities/types_task_TaskBatchUpdateResponse.md) | Interface | 454 | — | — |
| [BriefCriterion](../entities/types_task_BriefCriterion.md) | Interface | 460 | — | — |
| [TaskBrief](../entities/types_task_TaskBrief.md) | Interface | 467 | — | — |
| [RoutingRung](../entities/types_task_RoutingRung.md) | Interface | 481 | — | One model catalog entry that may execute a task or review its result. |
| [RoutingReviewer](../entities/types_task_RoutingReviewer.md) | Interface | 489 | `RoutingRung` | — |
| [TaskRouting](../entities/types_task_TaskRouting.md) | Interface | 494 | — | — |
| [RoutingIssue](../entities/types_task_RoutingIssue.md) | Interface | 507 | — | — |
| [RoutingCheck](../entities/types_task_RoutingCheck.md) | Interface | 517 | — | Whether a task's routing fits an assignee and the project's review policy, with a consistent replacement. |
| [CriterionProgress](../entities/types_task_CriterionProgress.md) | Interface | 535 | — | — |
| [TaskProgress](../entities/TaskProgress.md) | Interface | 542 | — | — |
| [TaskProgressHistoryEntry](../entities/TaskProgressHistoryEntry.md) | Interface | 549 | — | — |
| [TaskReference](../entities/types_task_TaskReference.md) | Interface | 556 | — | — |
| [TaskReferencePage](../entities/types_task_TaskReferencePage.md) | Interface | 563 | — | — |
| [TaskDetail](../entities/TaskDetail.md) | Interface | 564 | — | — |
| [ReactivationRequirementInput](../entities/types_task_ReactivationRequirementInput.md) | Interface | 572 | — | — |
| [ReactivationRequirement](../entities/ReactivationRequirement.md) | Interface | 575 | — | — |
| [TaskPostponementRecord](../entities/types_task_TaskPostponementRecord.md) | Interface | 579 | — | — |
| [TaskPostponementResponse](../entities/types_task_TaskPostponementResponse.md) | Interface | 585 | — | — |
| [TaskReviewRecord](../entities/types_task_TaskReviewRecord.md) | Interface | 587 | — | One recorded review. `owner_override` marks an explicit owner or operator override. |
| [RefusalNextStep](../entities/types_task_RefusalNextStep.md) | Interface | 592 | — | What a person or agent may do about a refusal, from the server's one refusal catalogue. |
| [RootBlocker](../entities/types_task_RootBlocker.md) | Interface | 598 | — | The first task in a dependency chain that is blocked for its own reason. |
| [TaskActionAvailability](../entities/types_task_TaskActionAvailability.md) | Interface | 599 | — | — |
| [ManualProvenanceExecutor](../entities/types_task_ManualProvenanceExecutor.md) | Interface | 601 | — | The executor of work that was delivered outside recorded runs. |
| [ManualProvenanceWrite](../entities/types_task_ManualProvenanceWrite.md) | Interface | 602 | — | — |
| [TaskActions](../entities/TaskActions.md) | Interface | 606 | — | — |
| [TaskCommand](../entities/TaskCommand.md) | Interface | 610 | — | — |
| [TaskStatus](../entities/types_task_TaskStatus.md) | Type alias | 51 | `'planned' \| 'active' \| 'resolved' \| 'postponed' \| 'closed'` | — |
| [TaskTerminalState](../entities/TaskTerminalState.md) | Type alias | 53 | `'canceled' \| 'superseded'` | Withdrawn work: canceled, or superseded when another task delivers its work (a clean replacement included). |
| [TaskDisplayedState](../entities/TaskDisplayedState.md) | Type alias | 55 | `TaskStatus \| TaskTerminalState` | What a task is shown as: its stored status, or its terminal state. |
| [ExternalLinkProvider](../entities/types_task_ExternalLinkProvider.md) | Type alias | 56 | `'github' \| 'gitlab' \| 'figma' \| 'sentry' \| 'custom' \| 'agdash' \| string` | — |
| [TaskImportDestination](../entities/types_task_TaskImportDestination.md) | Type alias | 310 | `'tasks' \| 'triage' \| 'auto'` | — |
| [TaskBulkAction](../entities/types_task_TaskBulkAction.md) | Type alias | 339 | <pre><code>&#124; &#39;set&#95;assignee&#39;&#10;    &#124; &#39;clear&#95;assignee&#39;&#10;    &#124; &#39;auto&#95;assign&#39;&#10;    &#124; &#39;set&#95;project&#39;&#10;    &#124; &#39;clear&#95;project&#39;&#10;    &#124; &#39;set&#95;milestone&#39;&#10;    &#124; &#39;clear&#95;milestone&#39;&#10;    &#124; &#39;set&#95;priority&#39;&#10;    &#124; &#39;add&#95;labels&#39;&#10;    &#124; &#39;remove&#95;labels&#39;&#10;    &#124; &#39;set&#95;flags&#39;&#10;    &#124; &#39;change&#95;status&#39;&#10;    &#124; &#39;delete&#39;</code></pre> | — |
| [TaskBulkOutcome](../entities/types_task_TaskBulkOutcome.md) | Type alias | 354 | `'updated' \| 'deleted' \| 'skipped' \| 'failed' \| 'would_update' \| 'would_delete'` | — |
| [TaskRoutingConflictMode](../entities/TaskRoutingConflictMode.md) | Type alias | 504 | `'refuse' \| 'warn'` | — |
| [TaskRoutingResolution](../entities/TaskRoutingResolution.md) | Type alias | 505 | `'check' \| 'apply_suggestion'` | — |
| [ReactivationRequirementKind](../entities/ReactivationRequirementKind.md) | Type alias | 571 | `'predecessor_accepted' \| 'date' \| 'owner_decision' \| 'linked_resolved'` | — |
