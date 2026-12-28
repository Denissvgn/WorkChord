# test_row_occupied_days Module

**Path:** `backend/tests/test_row_occupied_days.py`

## Description

Each capacity row's tasks and the whole working days they hold, projected and saved.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `command_transaction` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.models.calendar` | `Calendar` |
| `app.models.capacity` | `ProfileAbsence`, `ProfileAvailability` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMember`, `TeamMemberCapacityAdjustment`, `TeamMemberProfile`, `Vacation` |
| `app.routers` | `gantt` |
| `app.services` | `work_metrics` |
| `app.services.calendar_rules` | `AnnualCalendars`, `dates_within` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.scheduler_service` | `SchedulerService` |
| `app.services.team_service` | `TeamService` |
| `contextlib` | `asynccontextmanager`, `contextmanager` |
| `datetime` | `date`, `datetime`, `timezone` |
| `fastapi` | `Request` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `sqlalchemy` | `event`, `select` |
| `sqlalchemy.ext.asyncio` | `async_sessionmaker`, `create_async_engine` |
| `tests.support.authority` | `as_authority`, `http_authority_override` |
| `tests.test_scheduler_dependencies` | `make_plan` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_row_occupied_days.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_row_occupied_days.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 5 | 2 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `fixed_working_date` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `plan_api` | *(async)* `(db)` | `@asynccontextmanager` | The HTTP routes on the test's database: a preview rolls back, everything else commits. |
| `read` | *(async)* `(api, method, path, **kwargs)` | — | — |
| `projected` | *(async)* `(api, iteration_id)` | — | — |
| `apply` | *(async)* `(api, iteration_id, preview)` | — | — |
| `saved` | *(async)* `(api, iteration_id)` | — | — |
| `by_row` | `(rows)` | — | — |
| `add_work` | `(db, member, title, hours, **fields)` | — | — |
| `test_short_tasks_occupy_one_day_each_however_few_hours_they_hold` | *(async)* `(db_session)` | — | — |
| `test_a_task_over_several_days_holds_its_working_days_not_its_calendar_span` | *(async)* `(db_session)` | — | — |
| `test_started_work_does_not_hold_the_days_its_assignee_is_absent` | *(async)* `(db_session)` | — | — |
| `test_a_date_adjusted_to_no_capacity_inside_a_task_is_not_held` | *(async)* `(db_session)` | — | — |
| `test_waiting_days_are_not_occupied_days` | *(async)* `(db_session)` | — | — |
| `test_each_kind_of_work_is_counted_once_or_not_at_all` | *(async)* `(db_session)` | — | Parents, ended work, stopped work and work without dates, in the projected and in the saved figures. |
| `test_dates_kept_as_saved_are_held_in_the_projection_and_after_apply` | *(async)* `(db_session)` | — | — |
| `test_two_rows_of_one_person_each_count_their_own_days` | *(async)* `(db_session)` | — | — |
| `test_saved_dates_without_a_calendar_give_no_day_count` | *(async)* `(db_session)` | — | — |
| `own_week` | `(name, **fields)` | — | — |
| `counted_statements` | `(db)` | `@contextmanager` | The statements the database is sent while the block runs. |
| `test_the_chart_asks_the_database_as_often_for_many_rows_as_for_few` | *(async)* `(db_session)` | — | — |
| `test_the_read_for_all_rows_gives_what_each_row_is_given_alone` | *(async)* `(db_session)` | — | — |
| `time_off` | *(async)* `(api, member, first, last)` | — | — |
| `recorded_absence` | *(async)* `(api, member, first, last)` | — | — |
| `test_an_absence_without_a_practical_end_does_not_fail_the_chart` | *(async)* `(db_session, enter)` | `@pytest.mark.parametrize('enter', [recorded_absence, time_off])` | — |
| `test_an_absence_that_began_long_ago_on_an_iteration_that_did_too_is_read` | *(async)* `(db_session)` | — | — |
| `test_an_absence_entirely_in_the_far_future_takes_no_day` | *(async)* `(db_session)` | — | — |
| `test_a_saved_plan_walks_absent_dates_only_within_the_years_the_calendars_span` | `(starts, ranges, expected)` | `@pytest.mark.parametrize(('starts', 'ranges', 'expected'), [(date(2026, 1, 5), [(date(2026, 1, 5), date.max)], (date(2026, 1, 5), date(2027, 12, 31))), (date(2026, 1, 5), [(date.min, date.max)], (date(2026, 1, 5), date(2027, 12, 31))), (date.min, [(date.min, date.max)], (date(2026, 1, 1), date(2027, 12, 31))), (date(2026, 1, 5), [(date(9000, 1, 1), date.max)], None), (date(2026, 1, 5), [(date.min, date(2000, 1, 1))], None), (date(2026, 1, 5), [(date(2026, 1, 9), date(2026, 1, 9))], (date(2026, 1, 9), date(2026, 1, 9))), (date(2026, 1, 5), [(date(2026, 1, 9), date(2026, 1, 8))], None)])` | — |
| `every_date` | `(span)` | — | — |
| `test_a_calculation_takes_every_absent_date_from_the_iteration_start_on` | `(starts, entered, expected)` | `@pytest.mark.parametrize(('starts', 'entered', 'expected'), [(date(2025, 12, 8), (date(2025, 12, 22), date(2025, 12, 23)), (date(2025, 12, 22), date(2025, 12, 23))), (date(2026, 1, 5), (date(2027, 12, 30), date(2029, 1, 2)), (date(2027, 12, 30), date(2029, 1, 2))), (date(2026, 1, 5), (date(2025, 12, 22), date(2026, 1, 7)), (date(2026, 1, 5), date(2026, 1, 7))), (date(2026, 1, 5), (date(2025, 12, 22), date(2025, 12, 23)), None), (date(2026, 1, 5), (date(2026, 1, 9), date(2026, 1, 8)), None), (date(2026, 1, 5), (date(9999, 12, 29), date(9999, 12, 30)), (date(9999, 12, 29), date(9999, 12, 30)))])` | — |
| `test_a_calculation_overflows_on_a_range_that_ends_on_the_last_date` | `()` | — | — |
| `test_an_absence_on_a_row_whose_calendar_gives_no_working_hours_is_read` | *(async)* `(db_session)` | — | Such a calendar covers no year, so there is no date to ask about. |
| `test_the_chart_walks_time_off_only_across_the_days_it_shows` | *(async)* `(db_session, monkeypatch)` | — | — |
| `test_a_capacity_adjustment_on_the_last_dates_a_far_iteration_takes_is_read` | *(async)* `(db_session)` | — | — |
| `test_task_dates_far_apart_leave_the_day_count_unknown` | *(async)* `(db_session, first, last)` | `@pytest.mark.parametrize(('first', 'last'), [(date(2026, 1, 5), date.max), (date.min, date(2026, 1, 9)), (date(9999, 1, 1), date.max)])` | — |
| `session_on_each_database` | *(async)* `(request, sqlite_engine)` | `@pytest_asyncio.fixture(params=[pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])])` | — |
| `test_an_absence_from_before_a_rows_own_calendar_year_still_orders_its_work` | *(async)* `(session_on_each_database)` | — | The row's own calendar covers this year only; its absence of last December still counts in placement. |
| `adjustment` | `(member, first, last, percent)` | — | A dated capacity adjustment, written as it is stored. |
| `figures_of_a_calculation` | *(async)* `(api, iteration_id)` | — | The rows' figures of a preview, of its apply and of the chart read after it. |
| `test_a_row_at_zero_percent_holds_only_the_dates_lent_to_it` | *(async)* `(session_on_each_database)` | `@pytest.mark.usefixtures('http_authority_override')` | — |
| `test_a_row_added_at_zero_percent_holds_only_the_dates_adjusted_above_it` | *(async)* `(session_on_each_database)` | — | — |
| `test_started_work_holds_every_working_day_and_planned_work_the_days_its_row_can_work` | *(async)* `(session_on_each_database)` | — | — |
| `test_the_saved_plan_is_counted_with_the_capacity_the_row_has_now` | *(async)* `(session_on_each_database)` | — | — |
| `test_the_days_the_scheduler_reserves_are_the_days_counted_from_the_tasks_dates` | *(async)* `(session_on_each_database, monkeypatch)` | — | — |
| `test_a_preview_with_a_rebaseline_reason_gives_the_days_its_apply_and_the_chart_give` | *(async)* `(session_on_each_database)` | — | — |
