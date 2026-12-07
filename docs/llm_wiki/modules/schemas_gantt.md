# gantt Module

**Path:** `backend/app/schemas/gantt.py`

## Description

Gantt chart schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.iteration` | `InvertedDependency`, `IterationResponse` |
| `app.schemas.task` | `PrerequisiteAcceptanceFlag`, `TaskBatchUpdateItem` |
| `app.schemas.work_metrics` | `TaskMetricSignals` |
| `datetime` | `date` |
| `pydantic` | `BaseModel`, `Field` |
| `typing` | `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/routers/gantt.py"]
    n1["backend/app/schemas/__init__.py"]
    n2["backend/app/schemas/gantt.py"]
    n3["backend/app/schemas/iteration.py"]
    n4["backend/app/schemas/task.py"]
    n5["backend/app/schemas/work_metrics.py"]
    n6["backend/app/services/accepted_prerequisites.py"]
    n7["backend/app/services/llm_service.py"]
    n8["backend/app/services/scheduler_service.py"]
    n9["backend/tests/test_scheduler_dependencies.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n6
    n0 --> n8
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n3 --> n5
    n4 --> n5
    n6 --> n2
    n6 --> n4
    n7 --> n2
    n8 --> n2
    n9 --> n0
    n9 --> n2
    n9 --> n8
    click n0 "../modules/routers_gantt.md"
    click n1 "../modules/schemas___init__.md"
    click n2 "../modules/schemas_gantt.md"
    click n3 "../modules/schemas_iteration.md"
    click n4 "../modules/schemas_task.md"
    click n5 "../modules/schemas_work_metrics.md"
    click n6 "../modules/accepted_prerequisites.md"
    click n7 "../modules/llm_service.md"
    click n8 "../modules/scheduler_service.md"
    click n9 "../modules/test_scheduler_dependencies.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_gantt](../modules/routers_gantt.md) |
| Inbound | [schemas___init__](../modules/schemas___init__.md) |
| Inbound | [accepted_prerequisites](../modules/accepted_prerequisites.md) |
| Inbound | [llm_service](../modules/llm_service.md) |
| Inbound | [scheduler_service](../modules/scheduler_service.md) |
| Inbound | [test_scheduler_dependencies](../modules/test_scheduler_dependencies.md) |
| Outbound | [schemas_iteration](../modules/schemas_iteration.md) |
| Outbound | [schemas_task](../modules/schemas_task.md) |
| Outbound | [schemas_work_metrics](../modules/schemas_work_metrics.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [GanttAssignee](../entities/GanttAssignee.md) | Pydantic model | 13 | `BaseModel` | Assignee info for Gantt task. |
| [GanttMilestone](../entities/GanttMilestone.md) | Pydantic model | 23 | `BaseModel` | Milestone info for Gantt task editing. |
| [GanttTask](../entities/schemas_gantt_GanttTask.md) | Pydantic model | 32 | `TaskMetricSignals` | Task representation for Gantt chart. |
| [SchedulingDecision](../entities/schemas_gantt_SchedulingDecision.md) | Pydantic model | 72 | `BaseModel` | Explanation for a scheduling decision. |
| [UnscheduledReason](../entities/schemas_gantt_UnscheduledReason.md) | Type alias | 81 | `Literal['no_assignee', 'assignee_not_in_iteration', 'no_estimate', 'no_capacity', 'prerequisites_pending', 'predecessor_unscheduled', 'predecessor_postponed', 'deferred', 'blocked', 'not_placed']` | — |
| [DateRule](../entities/schemas_gantt_DateRule.md) | Type alias | 95 | `Literal['dates_incomplete', 'dates_inverted', 'outside_iteration', 'before_min_start_date']` | — |
| [WaitingOnTask](../entities/schemas_gantt_WaitingOnTask.md) | Pydantic model | 103 | `BaseModel` | A task a planned task waits on: postponed work, or the prerequisite behind idle days. |
| [UnscheduledTask](../entities/schemas_gantt_UnscheduledTask.md) | Pydantic model | 113 | `BaseModel` | A planned task the scheduler left without dates, and what would change that. |
| [KeptDatesTask](../entities/schemas_gantt_KeptDatesTask.md) | Pydantic model | 129 | `BaseModel` | A planned task the scheduler could not place; it keeps the dates it already had. |
| [IdleReason](../entities/schemas_gantt_IdleReason.md) | Type alias | 145 | `Literal['waits_for_prerequisite', 'earliest_start', 'fixed_dates', 'uninterrupted_slot']` | — |
| [IdleGap](../entities/schemas_gantt_IdleGap.md) | Pydantic model | 153 | `BaseModel` | Working days an assignee is left idle before the task that follows them on the row. |
| [AssigneeIdleDays](../entities/schemas_gantt_AssigneeIdleDays.md) | Pydantic model | 169 | `BaseModel` | An assignee's working days left idle inside the scheduled span, before the row's last work. |
| [WorkloadIssue](../entities/schemas_gantt_WorkloadIssue.md) | Pydantic model | 177 | `BaseModel` | Workload issue for a team member. |
| [AssignmentSelectionRefresh](../entities/AssignmentSelectionRefresh.md) | Pydantic model | 184 | `BaseModel` | — |
| [ScheduleResult](../entities/schemas_gantt_ScheduleResult.md) | Pydantic model | 193 | `BaseModel` | Result of scheduling operation. |
| [GanttResponse](../entities/schemas_gantt_GanttResponse.md) | Pydantic model | 210 | `BaseModel` | Full Gantt chart response. |
| [ScheduleApplyRequest](../entities/ScheduleApplyRequest.md) | Pydantic model | 223 | `BaseModel` | — |
| [SchedulePreviewRequest](../entities/SchedulePreviewRequest.md) | Pydantic model | 229 | `BaseModel` | Sandbox edits to dry-run through the real scheduler. |
| [SchedulePreviewResponse](../entities/schemas_gantt_SchedulePreviewResponse.md) | Pydantic model | 240 | `BaseModel` | Projected Gantt state after applying changes and rescheduling. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_no_waits` | `(tasks: list[WaitingOnTask]) -> bool` | — | — |
