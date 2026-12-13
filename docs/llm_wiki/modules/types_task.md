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
| Exports | `BriefCriterion`, `CascadeUpdateInfo`, `CriterionProgress`, `ExternalLink`, `ExternalLinkCreate`, `ExternalLinkProvider`, `ExternalLinkUpdate`, `GitHubExternalLinkCreate`, `GroundedAISuggestionResponse`, `GroundedFact`, `ManualProvenanceExecutor`, `ManualProvenanceWrite`, `ModelTask`, `ModelTaskPage`, `PrerequisiteAcceptanceFlag`, `ReactivationRequirement`, `ReactivationRequirementInput`, `ReactivationRequirementKind`, `RefusalNextStep`, `RootBlocker`, `RoutingCheck`, `RoutingIssue`, `RoutingReviewer`, `RoutingRung`, `SuggestedSubtask`, `Task`, `TaskAISuggestRequest`, `TaskActionAvailability`, `TaskActions`, `TaskAgentReadiness`, `TaskAgentReadinessCriterion`, `TaskApprovalRecord`, `TaskApprovalRecorderKind`, `TaskApprovalWrite`, `TaskApprovals`, `TaskAssignee`, `TaskBatchUpdateItem`, `TaskBatchUpdateRequest`, `TaskBatchUpdateResponse`, `TaskBatchUpdateResponseItem`, `TaskBrief`, `TaskBulkAction`, `TaskBulkOperationRequest`, `TaskBulkOperationResponse`, `TaskBulkOperationResult`, `TaskBulkOutcome`, `TaskClaimedBy`, `TaskCommand`, `TaskCreate`, `TaskDetail`, `TaskDisplayedState`, `TaskFormalizeResponse`, `TaskImportDestination`, `TaskImproveDescriptionResponse`, `TaskMergeApprovalReceipt`, `TaskMergeHold`, `TaskMergeRequest`, `TaskMilestone`, `TaskModelChoiceRequest`, `TaskModelOption`, `TaskModelOptions`, `TaskModelSaved`, `TaskMoveRequest`, `TaskPostponementRecord`, `TaskPostponementResponse`, `TaskProgress`, `TaskProgressHistoryEntry`, `TaskProject`, `TaskReadinessStage`, `TaskReference`, `TaskReferencePage`, `TaskReviewRecord`, `TaskRouting`, `TaskRoutingConflictMode`, `TaskRoutingResolution`, `TaskStatus`, `TaskStatusChangeResponse`, `TaskStatusLog`, `TaskStatusStats`, `TaskTerminalState`, `TaskTextContext`, `TaskTimelineItem`, `TaskTimelineResponse`, `TaskUpdate`, `TaskVersionConflictDetail`, `TasksImportRequest`, `TasksImportResponse` |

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
| Inbound | `frontend` (150) |
| Outbound | `frontend` (2) |

> All 151 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TaskAssignee](../entities/types_task_TaskAssignee.md) | Interface | 4 | — | — |
| [TaskClaimedBy](../entities/types_task_TaskClaimedBy.md) | Interface | 11 | — | — |
| [TaskProject](../entities/types_task_TaskProject.md) | Interface | 17 | — | — |
| [TaskMilestone](../entities/types_task_TaskMilestone.md) | Interface | 24 | — | — |
| [TaskAgentReadinessCriterion](../entities/types_task_TaskAgentReadinessCriterion.md) | Interface | 32 | — | — |
| [TaskAgentReadiness](../entities/types_task_TaskAgentReadiness.md) | Interface | 41 | — | — |
| [ExternalLink](../entities/types_task_ExternalLink.md) | Interface | 63 | — | — |
| [ExternalLinkCreate](../entities/types_task_ExternalLinkCreate.md) | Interface | 78 | — | — |
| [GitHubExternalLinkCreate](../entities/types_task_GitHubExternalLinkCreate.md) | Interface | 87 | — | — |
| [ExternalLinkUpdate](../entities/types_task_ExternalLinkUpdate.md) | Interface | 91 | — | — |
| [TaskMergeHold](../entities/TaskMergeHold.md) | Interface | 101 | — | Why Implemented work waits for its delivery pull request before it can be accepted. |
| [TaskMergeApprovalReceipt](../entities/TaskMergeApprovalReceipt.md) | Interface | 110 | — | An independent approval of the exact submitted delivery that waits for its merge: accepted, awaiting merge. |
| [Task](../entities/types_task_Task.md) | Interface | 133 | — | — |
| [PrerequisiteAcceptanceFlag](../entities/types_task_PrerequisiteAcceptanceFlag.md) | Interface | 230 | — | A prerequisite whose acceptance, which this work started on, was withdrawn or replaced. |
| [TaskCreate](../entities/types_task_TaskCreate.md) | Interface | 238 | — | — |
| [TaskUpdate](../entities/types_task_TaskUpdate.md) | Interface | 265 | `Partial<TaskCreate>` | — |
| [TaskMoveRequest](../entities/types_task_TaskMoveRequest.md) | Interface | 273 | — | — |
| [TaskVersionConflictDetail](../entities/TaskVersionConflictDetail.md) | Interface | 280 | — | — |
| [SuggestedSubtask](../entities/types_task_SuggestedSubtask.md) | Interface | 287 | — | — |
| [TaskFormalizeResponse](../entities/TaskFormalizeResponse.md) | Interface | 292 | — | — |
| [TaskImproveDescriptionResponse](../entities/TaskImproveDescriptionResponse.md) | Interface | 301 | — | — |
| [GroundedFact](../entities/types_task_GroundedFact.md) | Interface | 306 | — | — |
| [TaskAISuggestRequest](../entities/types_task_TaskAISuggestRequest.md) | Interface | 311 | — | — |
| [GroundedAISuggestionResponse](../entities/types_task_GroundedAISuggestionResponse.md) | Interface | 336 | — | — |
| [TasksImportRequest](../entities/types_task_TasksImportRequest.md) | Interface | 356 | — | — |
| [TaskTextContext](../entities/types_task_TaskTextContext.md) | Interface | 362 | — | — |
| [TasksImportResponse](../entities/types_task_TasksImportResponse.md) | Interface | 368 | — | — |
| [TaskMergeRequest](../entities/TaskMergeRequest.md) | Interface | 376 | — | — |
| [TaskBulkOperationRequest](../entities/types_task_TaskBulkOperationRequest.md) | Interface | 400 | — | — |
| [TaskBulkOperationResult](../entities/types_task_TaskBulkOperationResult.md) | Interface | 409 | — | — |
| [TaskBulkOperationResponse](../entities/types_task_TaskBulkOperationResponse.md) | Interface | 420 | — | — |
| [CascadeUpdateInfo](../entities/types_task_CascadeUpdateInfo.md) | Interface | 430 | — | — |
| [TaskStatusChangeResponse](../entities/types_task_TaskStatusChangeResponse.md) | Interface | 439 | — | — |
| [TaskStatusLog](../entities/types_task_TaskStatusLog.md) | Interface | 445 | — | — |
| [TaskStatusStats](../entities/types_task_TaskStatusStats.md) | Interface | 457 | — | — |
| [TaskTimelineItem](../entities/types_task_TaskTimelineItem.md) | Interface | 463 | — | — |
| [TaskTimelineResponse](../entities/types_task_TaskTimelineResponse.md) | Interface | 474 | — | — |
| [TaskBatchUpdateItem](../entities/types_task_TaskBatchUpdateItem.md) | Interface | 479 | — | — |
| [TaskBatchUpdateRequest](../entities/types_task_TaskBatchUpdateRequest.md) | Interface | 486 | — | — |
| [TaskBatchUpdateResponseItem](../entities/types_task_TaskBatchUpdateResponseItem.md) | Interface | 492 | — | — |
| [TaskBatchUpdateResponse](../entities/types_task_TaskBatchUpdateResponse.md) | Interface | 498 | — | — |
| [BriefCriterion](../entities/types_task_BriefCriterion.md) | Interface | 504 | — | — |
| [TaskBrief](../entities/types_task_TaskBrief.md) | Interface | 511 | — | — |
| [RoutingRung](../entities/types_task_RoutingRung.md) | Interface | 527 | — | One model catalog entry that may execute a task or review its result. |
| [RoutingReviewer](../entities/types_task_RoutingReviewer.md) | Interface | 535 | `RoutingRung` | — |
| [TaskRouting](../entities/types_task_TaskRouting.md) | Interface | 540 | — | — |
| [ModelTask](../entities/types_task_ModelTask.md) | Interface | 553 | — | — |
| [ModelTaskPage](../entities/types_task_ModelTaskPage.md) | Interface | 563 | — | — |
| [TaskModelOption](../entities/TaskModelOption.md) | Interface | 568 | — | — |
| [TaskModelOptions](../entities/types_task_TaskModelOptions.md) | Interface | 583 | `ModelTask` | — |
| [TaskModelChoiceRequest](../entities/TaskModelChoiceRequest.md) | Interface | 594 | — | — |
| [TaskModelSaved](../entities/types_task_TaskModelSaved.md) | Interface | 602 | — | — |
| [RoutingIssue](../entities/types_task_RoutingIssue.md) | Interface | 610 | — | — |
| [RoutingCheck](../entities/types_task_RoutingCheck.md) | Interface | 620 | — | Whether a task's routing fits an assignee and the project's review policy, with a consistent replacement. |
| [CriterionProgress](../entities/types_task_CriterionProgress.md) | Interface | 638 | — | — |
| [TaskProgress](../entities/TaskProgress.md) | Interface | 645 | — | — |
| [TaskProgressHistoryEntry](../entities/TaskProgressHistoryEntry.md) | Interface | 652 | — | — |
| [TaskReference](../entities/types_task_TaskReference.md) | Interface | 659 | — | — |
| [TaskReferencePage](../entities/types_task_TaskReferencePage.md) | Interface | 666 | — | — |
| [TaskDetail](../entities/TaskDetail.md) | Interface | 667 | — | — |
| [TaskApprovalRecord](../entities/types_task_TaskApprovalRecord.md) | Interface | 679 | — | An owner's approval, recorded on the owner's instruction. Advisory: it never accepts work. |
| [TaskApprovals](../entities/TaskApprovals.md) | Interface | 687 | — | — |
| [TaskApprovalWrite](../entities/types_task_TaskApprovalWrite.md) | Interface | 696 | — | — |
| [ReactivationRequirementInput](../entities/types_task_ReactivationRequirementInput.md) | Interface | 701 | — | — |
| [ReactivationRequirement](../entities/ReactivationRequirement.md) | Interface | 704 | — | — |
| [TaskPostponementRecord](../entities/types_task_TaskPostponementRecord.md) | Interface | 708 | — | — |
| [TaskPostponementResponse](../entities/types_task_TaskPostponementResponse.md) | Interface | 714 | — | — |
| [TaskReviewRecord](../entities/types_task_TaskReviewRecord.md) | Interface | 716 | — | One recorded review. `owner_override` marks an explicit owner or operator override. |
| [RefusalNextStep](../entities/types_task_RefusalNextStep.md) | Interface | 721 | — | What a person or agent may do about a refusal, from the server's one refusal catalogue. |
| [RootBlocker](../entities/types_task_RootBlocker.md) | Interface | 727 | — | The first task in a dependency chain that is blocked for its own reason. |
| [TaskActionAvailability](../entities/types_task_TaskActionAvailability.md) | Interface | 728 | — | — |
| [ManualProvenanceExecutor](../entities/types_task_ManualProvenanceExecutor.md) | Interface | 735 | — | The executor of work that was delivered outside recorded runs. |
| [ManualProvenanceWrite](../entities/types_task_ManualProvenanceWrite.md) | Interface | 736 | — | — |
| [TaskActions](../entities/TaskActions.md) | Interface | 740 | — | — |
| [TaskCommand](../entities/TaskCommand.md) | Interface | 744 | — | — |
| [TaskReadinessStage](../entities/TaskReadinessStage.md) | Type alias | 39 | `'planned' \| 'active' \| 'in_review' \| 'waiting_on_merge' \| 'done' \| 'postponed' \| 'canceled'` | — |
| [TaskStatus](../entities/types_task_TaskStatus.md) | Type alias | 56 | `'planned' \| 'active' \| 'resolved' \| 'postponed' \| 'closed'` | — |
| [TaskTerminalState](../entities/TaskTerminalState.md) | Type alias | 58 | `'canceled' \| 'superseded'` | Withdrawn work: canceled, or superseded when another task delivers its work (a clean replacement included). |
| [TaskDisplayedState](../entities/TaskDisplayedState.md) | Type alias | 60 | `TaskStatus \| TaskTerminalState` | What a task is shown as: its stored status, or its terminal state. |
| [ExternalLinkProvider](../entities/types_task_ExternalLinkProvider.md) | Type alias | 61 | `'github' \| 'gitlab' \| 'figma' \| 'sentry' \| 'custom' \| 'agdash' \| string` | — |
| [TaskImportDestination](../entities/types_task_TaskImportDestination.md) | Type alias | 354 | `'tasks' \| 'triage' \| 'auto'` | — |
| [TaskBulkAction](../entities/types_task_TaskBulkAction.md) | Type alias | 383 | <pre><code>&#124; &#39;set&#95;assignee&#39;&#10;    &#124; &#39;clear&#95;assignee&#39;&#10;    &#124; &#39;auto&#95;assign&#39;&#10;    &#124; &#39;set&#95;project&#39;&#10;    &#124; &#39;clear&#95;project&#39;&#10;    &#124; &#39;set&#95;milestone&#39;&#10;    &#124; &#39;clear&#95;milestone&#39;&#10;    &#124; &#39;set&#95;priority&#39;&#10;    &#124; &#39;add&#95;labels&#39;&#10;    &#124; &#39;remove&#95;labels&#39;&#10;    &#124; &#39;set&#95;flags&#39;&#10;    &#124; &#39;change&#95;status&#39;&#10;    &#124; &#39;delete&#39;</code></pre> | — |
| [TaskBulkOutcome](../entities/types_task_TaskBulkOutcome.md) | Type alias | 398 | `'updated' \| 'deleted' \| 'skipped' \| 'failed' \| 'would_update' \| 'would_delete'` | — |
| [TaskRoutingConflictMode](../entities/TaskRoutingConflictMode.md) | Type alias | 550 | `'refuse' \| 'warn'` | — |
| [TaskRoutingResolution](../entities/TaskRoutingResolution.md) | Type alias | 551 | `'check' \| 'apply_suggestion'` | — |
| [TaskApprovalRecorderKind](../entities/TaskApprovalRecorderKind.md) | Type alias | 677 | `'person' \| 'operator_key' \| 'local_operator' \| 'pm_agent'` | Who recorded an owner's approval: a signed-in owner or operator, the operator key, a trusted-local admin, or the PM agent. |
| [ReactivationRequirementKind](../entities/ReactivationRequirementKind.md) | Type alias | 700 | `'predecessor_accepted' \| 'date' \| 'owner_decision' \| 'linked_resolved'` | — |
