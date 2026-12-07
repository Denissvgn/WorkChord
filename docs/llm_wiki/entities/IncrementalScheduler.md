# IncrementalScheduler

**Location:** `backend/app/services/scheduler_service.py:1765`
**Kind:** Class
**Bases:** —
**Module:** [scheduler_service](../modules/scheduler_service.md)

## Description

Handles incremental rescheduling when a single task changes.

Instead of rescheduling the entire iteration (O(N)), this scheduler:
1. Detects what changed on a task
2. Identifies only the affected tasks (dependents, same-assignee tasks)
3. Reschedules only the affected subset (O(A) where A << N)

Performance: O(A) instead of O(N), typically 10x faster for single-task changes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(scheduler_service: SchedulerService)` | — | — |
| `reschedule_affected` | *(async)* `(change: TaskChange) -> RescheduleResult` | — | Reschedule only tasks affected by the change. |
| `_find_affected_tasks` | *(async)* `(change: TaskChange) -> set[int]` | — | Find all tasks affected by the change. |
| `_find_all_dependents` | *(async)* `(task_id: int) -> set[int]` | — | Find all tasks that depend on this task (recursive BFS). |
| `_find_assignee_tasks` | *(async)* `(iteration_id: int, assignee_id: int) -> set[int]` | — | Find all tasks assigned to a specific person in the iteration. |
| `_reschedule_subset` | *(async)* `(iteration_id: int, affected_task_ids: set[int]) -> RescheduleResult` | — | Reschedule only the affected tasks. |
| `detect_changes` | `(old_task: Task, new_effort: Optional[int] = None, new_assignee_id: Optional[int] = None, new_priority: Optional[int] = None, new_min_start_date: Optional[date] = None, new_max_end_date: Optional[date] = None) -> list[TaskChange]` | `@staticmethod` | Detect what changed between old task state and new values. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IncrementalScheduler (backend/app/services/scheduler_service.py)"]
    n1["test_scheduling_sees_a_close_committed_after_the_iteration_was_loaded (backend/tests/test_iteration_closure.py)"]
    n2["test_terminal_dates_do_not_take_the_next_slot_in_an_open_iteration (backend/tests/test_iteration_closure.py)"]
    n3["test_incremental_schedule_excludes_inherited_deferred_work (backend/tests/test_planning_read_models.py)"]
    n4["test_unstarted_work_starts_no_earlier_than_workspace_today (backend/tests/test_schedule_working_date.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/scheduler_service.md"
    click n1 "../modules/test_iteration_closure.md"
    click n2 "../modules/test_iteration_closure.md"
    click n3 "../modules/test_planning_read_models.md"
    click n4 "../modules/test_schedule_working_date.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [scheduler_service](../modules/scheduler_service.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_scheduling_sees_a_close_committed_after_the_iteration_was_loaded` | call | [test_iteration_closure](../modules/test_iteration_closure.md) | 1 |
| `test_terminal_dates_do_not_take_the_next_slot_in_an_open_iteration` | call | [test_iteration_closure](../modules/test_iteration_closure.md) | 1 |
| `test_incremental_schedule_excludes_inherited_deferred_work` | call | [test_planning_read_models](../modules/test_planning_read_models.md) | 1 |
| `test_unstarted_work_starts_no_earlier_than_workspace_today` | call | [test_schedule_working_date](../modules/test_schedule_working_date.md) | 1 |
