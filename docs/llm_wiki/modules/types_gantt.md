# gantt Module

**Path:** `frontend/src/types/gantt.ts`

## Description

_Auto-generated from `frontend/src/types/gantt.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./iteration` | `Iteration` | Declaration | erased |
| `./task` | `PrerequisiteAcceptanceFlag`, `TaskUpdate` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AssigneeIdleDays`, `CapacityIssue`, `CapacityIssueIteration`, `CapacityIssueTask`, `DateRule`, `ExplainScheduleDetailLevel`, `ExplainScheduleRequest`, `ExplainScheduleResponse`, `GanttResponse`, `GanttTask`, `IdleGap`, `IdleReason`, `InvertedDependency`, `KeptDatesTask`, `RowDays`, `ScheduleDecisionExplanation`, `SchedulePreviewResponse`, `ScheduleResult`, `SchedulingDecision`, `UnscheduledReason`, `UnscheduledTask`, `WaitingOnTask`, `WorkloadAnalysis`, `WorkloadIssue` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/types/gantt.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/types_gantt.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (30) |
| Outbound | `frontend` (2) |

> All 32 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [GanttTask](../entities/types_gantt_GanttTask.md) | Interface | 6 | — | — |
| [InvertedDependency](../entities/types_gantt_InvertedDependency.md) | Interface | 64 | — | — |
| [GanttResponse](../entities/types_gantt_GanttResponse.md) | Interface | 73 | — | — |
| [WaitingOnTask](../entities/types_gantt_WaitingOnTask.md) | Interface | 90 | — | A task a planned task waits on: postponed work, or the prerequisite behind idle days. |
| [UnscheduledTask](../entities/types_gantt_UnscheduledTask.md) | Interface | 98 | — | A planned task the scheduler left without dates, with the cause and the server's English hint. |
| [KeptDatesTask](../entities/types_gantt_KeptDatesTask.md) | Interface | 114 | — | A planned task the scheduler could not place; it keeps the dates it already had. |
| [IdleGap](../entities/types_gantt_IdleGap.md) | Interface | 130 | — | Working days an assignee is left idle before the task that follows them on the row. |
| [AssigneeIdleDays](../entities/types_gantt_AssigneeIdleDays.md) | Interface | 146 | — | An assignee's working days left idle inside the scheduled span, before the row's last work. |
| [CapacityIssueIteration](../entities/CapacityIssueIteration.md) | Interface | 154 | — | An iteration that shares a person's capacity on the days in conflict. |
| [CapacityIssueTask](../entities/CapacityIssueTask.md) | Interface | 169 | — | A task whose saved commitment holds hours on the days a commitment issue names. |
| [CapacityIssue](../entities/CapacityIssue.md) | Interface | 180 | — | — |
| [RowDays](../entities/types_gantt_RowDays.md) | Interface | 202 | — | One capacity row's work in tasks and whole working days; never converted to or from hours. |
| [ScheduleResult](../entities/types_gantt_ScheduleResult.md) | Interface | 212 | — | — |
| [SchedulePreviewResponse](../entities/types_gantt_SchedulePreviewResponse.md) | Interface | 226 | — | Server dry-run of sandbox edits through the real scheduler (nothing persisted). |
| [SchedulingDecision](../entities/types_gantt_SchedulingDecision.md) | Interface | 234 | — | — |
| [WorkloadIssue](../entities/types_gantt_WorkloadIssue.md) | Interface | 242 | — | — |
| [ExplainScheduleRequest](../entities/types_gantt_ExplainScheduleRequest.md) | Interface | 250 | — | — |
| [ScheduleDecisionExplanation](../entities/types_gantt_ScheduleDecisionExplanation.md) | Interface | 254 | — | — |
| [WorkloadAnalysis](../entities/types_gantt_WorkloadAnalysis.md) | Interface | 261 | — | — |
| [ExplainScheduleResponse](../entities/types_gantt_ExplainScheduleResponse.md) | Interface | 266 | — | — |
| [UnscheduledReason](../entities/types_gantt_UnscheduledReason.md) | Type alias | 86 | <pre><code>&#39;no&#95;assignee&#39; &#124; &#39;assignee&#95;not&#95;in&#95;iteration&#39; &#124; &#39;no&#95;estimate&#39; &#124; &#39;no&#95;capacity&#39;&#10;    &#124; &#39;prerequisites&#95;pending&#39; &#124; &#39;predecessor&#95;unscheduled&#39; &#124; &#39;predecessor&#95;postponed&#39; &#124; &#39;deferred&#39; &#124; &#39;blocked&#39; &#124; &#39;not&#95;placed&#39;</code></pre> | — |
| [DateRule](../entities/types_gantt_DateRule.md) | Type alias | 95 | `'dates_incomplete' \| 'dates_inverted' \| 'outside_iteration' \| 'before_min_start_date'` | — |
| [IdleReason](../entities/types_gantt_IdleReason.md) | Type alias | 127 | `'waits_for_prerequisite' \| 'earliest_start' \| 'fixed_dates' \| 'uninterrupted_slot'` | — |
| [ExplainScheduleDetailLevel](../entities/ExplainScheduleDetailLevel.md) | Type alias | 248 | `'brief' \| 'full'` | — |
