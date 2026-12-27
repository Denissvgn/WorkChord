# MemberSchedule

**Location:** `backend/app/services/scheduler_service.py:91`
**Kind:** Class
**Bases:** —
**Module:** [scheduler_service](../modules/scheduler_service.md)

**Decorators:** `@dataclass`

## Description

Optimized schedule tracking with O(D) slot finding using sliding window.

Performance optimizations:
1. Date-to-index mapping for O(1) lookups
2. Lazy caching of available dates with invalidation
3. Sliding window algorithm for find_uninterrupted_slot (O(D) vs O(D²))

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `member_id` | `int` | *required* | — |
| `member_name` | `str` | *required* | — |
| `capacity_days` | `float` | *required* | — |
| `working_dates` | `list[date]` | `field(default_factory=list)` | — |
| `vacation_dates` | `set[date]` | `field(default_factory=set)` | — |
| `holiday_dates` | `set[date]` | `field(default_factory=set)` | — |
| `weekend_days` | `set[int]` | `field(default_factory=lambda: {5, 6})` | — |
| `allocated_dates` | `dict[date, int]` | `field(default_factory=dict)` | — |
| `allocated_days` | `float` | `0.0` | — |
| `nominal_day_hours` | `float` | `8.0` | — |
| `productivity_factor` | `float` | `1.0` | — |
| `short_dates` | `set[date]` | `field(default_factory=set)` | — |
| `annual_calendars` | `AnnualCalendars \| None` | `None` | — |
| `dated_factors` | `dict[date, float]` | `field(default_factory=dict)` | — |
| `_date_to_idx` | `dict[date, int]` | `field(default_factory=dict, repr=False)` | — |
| `_available_cache` | `Optional[list[date]]` | `field(default=None, repr=False)` | — |
| `_cache_valid` | `bool` | `field(default=False, repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__post_init__` | `()` | — | Build date-to-index mapping after initialization. |
| `_rebuild_index` | `() -> None` | — | Build date-to-index mapping for O(1) lookups. |
| `_invalidate_cache` | `() -> None` | — | Invalidate the available dates cache. |
| `get_available_dates` | `() -> list[date]` | — | Get dates that are available (working and not allocated). |
| `can_schedule_uninterrupted` | `(start_date: date, effort_days: int) -> bool` | — | Check if task can be scheduled without interruption (no vacations in between). |
| `find_next_available_date` | `(earliest_start: date) -> Optional[date]` | — | Find the first available working date on or after earliest_start. |
| `find_uninterrupted_slot` | `(earliest_start: date, effort_days: int) -> Optional[date]` | — | Find the earliest date where effort_days contiguous working days are available. |
| `_is_projectable_working_day` | `(day: date) -> bool` | — | Working-day check for dates that may lie outside the iteration period. |
| `_day_capacity` | `(day: date, by_hours: bool) -> float` | — | Productive capacity of a projectable working day: hours, or 1 per usable day. |
| `is_productive_day` | `(day: date) -> bool` | — | A working day on which this row can do work (not a weekend, holiday, absence or zero-capacity date). |
| `saved_days` | `(first_day: date, last_day: date, *, started: bool) -> list[date]` | — | The days a task with these dates holds on this row. |
| `find_free_slot_before` | `(earliest_start: date, last_day: date, effort_days: int, required_hours: float \| None = None) -> Optional[date]` | — | The earliest start on or after ``earliest_start`` from which the effort fits entirely in free |
| `allocate` | `(start_date: date, effort_days: int, task_id: int, accounting_days: Optional[float] = None, required_hours: float \| None = None) -> tuple[date, date]` | — | Reserve whole working dates, including overflow, until the requested effort fits. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MemberSchedule (backend/app/services/scheduler_service.py)"]
    n1["SchedulerService._build_member_schedules (backend/app/services/scheduler_service.py)"]
    n2["SchedulerService._check_workload_balance (backend/app/services/scheduler_service.py)"]
    n3["SchedulerService._idle_days (backend/app/services/scheduler_service.py)"]
    n4["SchedulerService._idle_gap (backend/app/services/scheduler_service.py)"]
    n5["SchedulerService._place_in_free_days (backend/app/services/scheduler_service.py)"]
    n6["SchedulerService._row_days (backend/app/services/scheduler_service.py)"]
    n7["SchedulerService._schedule_composite_task (backend/app/services/scheduler_service.py)"]
    n8["SchedulerService._schedule_leaf_task (backend/app/services/scheduler_service.py)"]
    n9["SchedulerService._unscheduled_tasks (backend/app/services/scheduler_service.py)"]
    n10["SchedulerService.saved_row_days (backend/app/services/scheduler_service.py)"]
    n11["test_short_workday_and_overflow_are_reserved_for_the_person (backend/tests/test_profile_capacity.py)"]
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
    click n0 "../modules/scheduler_service.md"
    click n1 "../modules/scheduler_service.md"
    click n2 "../modules/scheduler_service.md"
    click n3 "../modules/scheduler_service.md"
    click n4 "../modules/scheduler_service.md"
    click n5 "../modules/scheduler_service.md"
    click n6 "../modules/scheduler_service.md"
    click n7 "../modules/scheduler_service.md"
    click n8 "../modules/scheduler_service.md"
    click n9 "../modules/scheduler_service.md"
    click n10 "../modules/scheduler_service.md"
    click n11 "../modules/test_profile_capacity.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [scheduler_service](../modules/scheduler_service.md) | 13 | `_available_cache`, `_cache_valid`, `_date_to_idx`, `allocated_dates`, `allocated_days`, `annual_calendars`, `capacity_days`, `dated_factors`, `holiday_dates`, `member_id`, `member_name`, `nominal_day_hours` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SchedulerService._build_member_schedules` | call | [scheduler_service](../modules/scheduler_service.md) | 1 |
| `SchedulerService._build_member_schedules` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._check_workload_balance` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._idle_days` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._idle_gap` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._place_in_free_days` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._row_days` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._schedule_composite_task` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._schedule_leaf_task` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService._unscheduled_tasks` | type_reference | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulerService.saved_row_days` | call | [scheduler_service](../modules/scheduler_service.md) | 1 |
| `test_short_workday_and_overflow_are_reserved_for_the_person` | call | [test_profile_capacity](../modules/test_profile_capacity.md) | 1 |
