# SchedulerService

**Location:** `backend/app/services/scheduler_service.py:426`
**Kind:** Class
**Bases:** —
**Module:** [scheduler_service](../modules/scheduler_service.md)

## Description

Service for automatic task scheduling.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `refresh_rules` | *(async)* `() -> None` | — | Pick up the stored scheduling rules override before planning. |
| `schedule_iteration` | *(async)* `(iteration_id: int, *, commit: bool = True, expected_revision: int \| None = None, expected_planning_revision: int \| None = None, commit_baseline: bool = False, protect_issued: bool = False, rebaseline_reason: str \| None = None, follow_date: date \| None = None, anchor_task_id: int \| None = None, check_publish: bool = False) -> ScheduleResult` | `@atomic_command` | Schedule an iteration, optionally leaving commit ownership to the caller. |
| `_with_commitment_issues` | `(issues: list[dict], published: list[dict]) -> list[dict]` | `@classmethod` | Replace the saved-commitment findings of the check before the run with those of its publish. |
| `follow_actual_dates` | *(async)* `(task: Task, today: date, *, started: bool = False) -> list[int]` | — | Move planned work to what really happened after ``task`` started or finished. |
| `_date_rule_violation` | `(task: Task, saved: tuple[date \| None, date \| None], iteration: Iteration) -> str \| None` | `@staticmethod` | The first rule the saved dates break for this iteration, or None when they are valid. |
| `_date_rule_message` | `(rule: str, task: Task, iteration_dates: tuple[date, date] \| None = None) -> str` | — | — |
| `_unscheduled_tasks` | `(all_tasks: Sequence[Task], member_schedules: dict[int, 'MemberSchedule'], known_reasons: dict[int, str], messages: dict[int, str] \| None = None, before_dates: dict[int, tuple[date \| None, date \| None]] \| None = None, *, kept_dates: dict[int, str \| None] \| None = None, incomplete_ids: set[int] \| None = None, postponed_waits: dict[int, list[Task]] \| None = None, iteration_dates: tuple[date, date] \| None = None, planning_start: date \| None = None, satisfied_ids: set[int] \| None = None) -> tuple[list[UnscheduledTask], list[KeptDatesTask]]` | — | Planned leaf tasks the run could not place, each with the first cause that applies. |
| `_kept_dates_notes` | `(task: Task, by_id: dict[int, Task], kept_dates: dict[int, str \| None], planning_start: date \| None, satisfied_ids: set[int]) -> list[str]` | `@staticmethod` | Limits of dates kept as saved: they were not checked against the plan the run placed. |
| `_build_member_schedules` | *(async)* `(iteration: Iteration, team_members: Sequence[TeamMember]) -> dict[int, MemberSchedule]` | — | Build schedule tracking for each team member. |
| `_row_factors` | `(member: TeamMember, dated, quota_row: bool) -> tuple[float, dict[date, float]]` | `@staticmethod` | A row's productive factor on a date without a dated adjustment, and on each date with one. |
| `_calculation_absence_dates` | `(ranges, iteration: Iteration) -> set[date]` | `@staticmethod` | A row's absent dates, as a schedule calculation places work by them. |
| `_saved_plan_absence_dates` | `(ranges, iteration: Iteration, coverage: AnnualCalendars) -> set[date]` | `@staticmethod` | A row's absent dates from the start of its iteration on, in the years its calendars span. |
| `saved_row_days` | *(async)* `(iteration: Iteration, members: Sequence[TeamMember], tasks: Sequence[Task]) -> list[RowDays]` | — | Every row's tasks and the working days their saved dates hold, by the capacity the rows have now. |
| `_counts_in_effort` | `(task: Task) -> bool` | — | Whether a row's planned effort hours include the task: current leaf work that is not deferred. |
| `_row_days` | `(schedules: dict[int, MemberSchedule], tasks: Sequence[Task]) -> list[RowDays]` | — | Count each row's tasks and the distinct working days their dates hold. |
| `_topological_sort` | `(tasks: list[Task]) -> list[Task]` | — | Sort tasks respecting dependencies. |
| `_topological_sort_children` | `(children: list[Task], child_ids: set[int]) -> list[Task]` | — | Sort child tasks respecting internal dependencies, then by (is_optional, priority). |
| `_get_dependency_depth` | `(task: Task, all_tasks: Sequence[Task]) -> int` | — | Get the depth of a task in dependency chain. |
| `_calculate_adjusted_effort` | `(task: Task) -> int` | — | Calculate adjusted effort days after applying assignee coefficients. |
| `_build_task_context` | `(task: Task, task_can_fit_before_vacation: dict[int, bool]) -> dict` | — | Build task context dictionary for YAML pass filters and sorting. |
| `_effective_flags` | `(task)` | — | — |
| `_postponed_waits` | `(all_tasks: Sequence[Task], task_map: dict[int, Task]) -> dict[int, list[Task]]` | — | Planned leaves that wait on postponed work, each with the postponed tasks it waits on. |
| `_postponed_wait_message` | `(postponed: Sequence[Task]) -> str` | `@staticmethod` | — |
| `_holds_no_schedule` | `(task) -> bool` | — | Deferred work is backlog and postponed work is stopped: neither is placed nor occupies capacity. |
| `_planning_start` | `(iteration: Iteration) -> date` | `@staticmethod` | Keep new forecasts on or after the workspace's current working date. |
| `_schedule_leaf_task` | *(async)* `(task: Task, iteration: Iteration, member_schedules: dict[int, MemberSchedule], decisions: list[SchedulingDecision], task_map: dict[int, Task], earliest_start: Optional[date] = None)` | — | Schedule a leaf task (no children). |
| `_place_in_free_days` | `(task: Task, iteration: Iteration, member_schedules: dict[int, MemberSchedule], decisions: list[SchedulingDecision], task_map: dict[int, Task], earliest_start: date, cursor: date) -> bool` | — | Place a ready task in free days its row left before already placed work, if it fits there. |
| `_idle_days` | `(member_schedules: dict[int, MemberSchedule], task_map: dict[int, Task], span_start: date, planned_ids: set[int], satisfied_ids: set[int], kept_ids: set[int]) -> list[AssigneeIdleDays]` | — | Each row's working days left idle before its last work in this run, with the task that follows them. |
| `_idle_gap` | `(run: list[date], task_id: int, task_map: dict[int, Task], schedule: MemberSchedule, planned_ids: set[int], satisfied_ids: set[int]) -> IdleGap` | — | — |
| `_schedule_composite_task` | *(async)* `(task: Task, iteration: Iteration, member_schedules: dict[int, MemberSchedule], decisions: list[SchedulingDecision], task_map: dict[int, Task], parent_earliest_start: Optional[date] = None)` | — | Schedule a composite task (with children). |
| `_get_earliest_start` | `(task: Task, iteration_start: date, task_map: dict[int, Task]) -> date` | — | Get earliest possible start date based on dependencies. |
| `_update_composite_task_dates` | `(task: Task, iteration: Iteration, decisions: list[SchedulingDecision])` | — | Update a composite task's dates based on its children. |
| `_check_workload_balance` | `(member_schedules: dict[int, MemberSchedule]) -> list[WorkloadIssue]` | — | Check for workload imbalances. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SchedulerService (backend/app/services/scheduler_service.py)"]
    n1["get_gantt_data (backend/app/routers/gantt.py)"]
    n2["get_scheduler_service (backend/app/routers/gantt.py)"]
    n3["preview_iteration_schedule (backend/app/routers/gantt.py)"]
    n4["schedule_iteration (backend/app/routers/gantt.py)"]
    n5["explain_schedule (backend/app/routers/llm.py)"]
    n6["batch_update_tasks (backend/app/routers/tasks.py)"]
    n7["get_scheduler_service (backend/app/routers/tasks.py)"]
    n8["AgentPlanningService.__init__ (backend/app/services/agent_planning_service.py)"]
    n9["AgentWorkService._follow_actual_dates (backend/app/services/agent_work_service.py)"]
    n10["IncrementalScheduler.__init__ (backend/app/services/scheduler_service.py)"]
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
    click n0 "../modules/scheduler_service.md"
    click n1 "../modules/routers_gantt.md"
    click n2 "../modules/routers_gantt.md"
    click n3 "../modules/routers_gantt.md"
    click n4 "../modules/routers_gantt.md"
    click n5 "../modules/routers_llm.md"
    click n6 "../modules/tasks.md"
    click n7 "../modules/tasks.md"
    click n8 "../modules/agent_planning_service.md"
    click n9 "../modules/agent_work_service.md"
    click n10 "../modules/scheduler_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [scheduler_service](../modules/scheduler_service.md) | 34 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_gantt_data` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |
| `get_scheduler_service` | call | [routers_gantt](../modules/routers_gantt.md) | 1 |
| `get_scheduler_service` | type_reference | [routers_gantt](../modules/routers_gantt.md) | — |
| `preview_iteration_schedule` | type_reference | [routers_gantt](../modules/routers_gantt.md) | — |
| `schedule_iteration` | type_reference | [routers_gantt](../modules/routers_gantt.md) | — |
| `explain_schedule` | call | [routers_llm](../modules/routers_llm.md) | 1 |
| `batch_update_tasks` | type_reference | [tasks](../modules/tasks.md) | — |
| `get_scheduler_service` | call | [tasks](../modules/tasks.md) | 1 |
| `get_scheduler_service` | type_reference | [tasks](../modules/tasks.md) | — |
| `AgentPlanningService.__init__` | call | [agent_planning_service](../modules/agent_planning_service.md) | 1 |
| `AgentWorkService._follow_actual_dates` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `IncrementalScheduler.__init__` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |

> References: showing 12 of 85 logical references; 73 omitted by the 12-row generated summary limit.
