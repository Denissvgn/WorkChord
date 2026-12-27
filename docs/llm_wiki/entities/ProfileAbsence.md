# ProfileAbsence

**Location:** `backend/app/models/capacity.py:34`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_capacity](../modules/models_capacity.md)

## Description

Canonical profile absence with optimistic versioning, a retained tombstone and provenance. Legacy vacation IDs remain linked through adapter rows. Overlapping ranges are counted as a union, and iteration snapshot restoration does not overwrite person availability.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `profile_id` | `Mapped[int]` | `mapped_column(ForeignKey('team_member_profiles.id', ondelete='CASCADE'), index=True)` | — |
| `start_date` | `Mapped[date]` | `mapped_column(Date, nullable=False)` | — |
| `end_date` | `Mapped[date]` | `mapped_column(Date, nullable=False)` | — |
| `version` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=1)` | — |
| `deleted` | `Mapped[bool]` | `mapped_column(nullable=False, default=False)` | — |
| `provenance` | `Mapped[list]` | `mapped_column(JSON, nullable=False, default=list)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProfileAbsence (backend/app/models/capacity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["CapacityService.save_absence (backend/app/services/capacity_service.py)"]
    n4["backend/app/services/profile_merge_service.py"]
    n5["backend/app/services/team_service.py"]
    n6["test_routing_preserves_single_year_ratios_and_uses_each_annual_nominal (backend/tests/test_annual_calendar_coverage.py)"]
    n7["backend/tests/test_profile_capacity.py"]
    n8["test_started_work_holds_every_working_day_and_planned_work_the_days_its_row_can_work (backend/tests/test_row_occupied_days.py)"]
    n9["test_the_saved_plan_is_counted_with_the_capacity_the_row_has_now (backend/tests/test_row_occupied_days.py)"]
    n10["test_retained_absence_rolls_back_agent_disablement (backend/tests/test_team_directory_cleanup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/models_capacity.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/capacity_service.md"
    click n4 "../modules/profile_merge_service.md"
    click n5 "../modules/team_service.md"
    click n6 "../modules/test_annual_calendar_coverage.md"
    click n7 "../modules/test_profile_capacity.md"
    click n8 "../modules/test_row_occupied_days.md"
    click n9 "../modules/test_row_occupied_days.md"
    click n10 "../modules/test_team_directory_cleanup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_capacity](../modules/models_capacity.md) | 0 | `deleted`, `end_date`, `id`, `profile_id`, `provenance`, `start_date`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `CapacityService.save_absence` | call | [capacity_service](../modules/capacity_service.md) | 1 |
| `profile_merge_service` | import | [profile_merge_service](../modules/profile_merge_service.md) | — |
| `team_service` | import | [team_service](../modules/team_service.md) | — |
| `test_routing_preserves_single_year_ratios_and_uses_each_annual_nominal` | call | [test_annual_calendar_coverage](../modules/test_annual_calendar_coverage.md) | 1 |
| `test_profile_capacity` | import | [test_profile_capacity](../modules/test_profile_capacity.md) | — |
| `test_started_work_holds_every_working_day_and_planned_work_the_days_its_row_can_work` | call | [test_row_occupied_days](../modules/test_row_occupied_days.md) | 1 |
| `test_the_saved_plan_is_counted_with_the_capacity_the_row_has_now` | call | [test_row_occupied_days](../modules/test_row_occupied_days.md) | 1 |
| `test_retained_absence_rolls_back_agent_disablement` | call | [test_team_directory_cleanup](../modules/test_team_directory_cleanup.md) | 1 |
