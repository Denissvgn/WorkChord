# test_iteration_closure Module

**Path:** `backend/tests/test_iteration_closure.py`

## Description

Closing terminal work releases its reservations from the iteration's working date.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict` |
| `app.config` | `get_settings` |
| `app.models.capacity` | `PlanningState` |
| `app.models.identity` | `CommandAudit` |
| `app.models.iteration` | `Iteration`, `Iteration`, `Iteration` |
| `app.models.recovery` | `TaskScheduleBaseline` |
| `app.models.task` | `Task` |
| `app.models.task_replacement` | `TaskReplacement` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.models.team_member` | `TeamMemberCapacityAdjustment` |
| `app.services` | `work_metrics` |
| `app.services.agent_routing_service` | `AgentRoutingService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.language_service` | `task_requires_schedule_message` |
| `app.services.scheduler_service` | `IncrementalScheduler`, `SchedulerService`, `IncrementalScheduler`, `SchedulerService` |
| `app.services.team_service` | `TeamService` |
| `asyncio` | `asyncio` |
| `datetime` | `UTC`, `date`, `datetime` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.test_capacity_adjustments` | `FIRST`, `SECOND`, `THIRD`, `shared_person` |
| `tests.test_iteration_date_move` | `human`, `managed`, `operator` |
| `tests.test_review_provenance` | `database_engines` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_closure.py"]
    n1 --> n0
    click n1 "../modules/test_iteration_closure.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `working_date` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `readiness` | *(async)* `(api, iteration_id)` | — | — |
| `projection` | *(async)* `(api, profile_id)` | — | — |
| `preview` | *(async)* `(api, iteration_id)` | — | — |
| `test_manager_closes_once_and_releases_only_remaining_shared_hours` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_remaining_leaf_blocks_close_and_plan_names_its_state` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, state)` | `@database_engines`, `@pytest.mark.parametrize('state', ['planned', 'active', 'resolved', 'postponed'])` | — |
| `test_terminal_dates_do_not_take_the_next_slot_in_an_open_iteration` | *(async)* `(db_session, profile_factory, team_member_factory, incremental)` | `@pytest.mark.parametrize('incremental', [False, True])` | — |
| `test_scheduling_sees_a_close_committed_after_the_iteration_was_loaded` | *(async)* `(db_session, profile_factory, team_member_factory, incremental)` | `@pytest.mark.parametrize('incremental', [False, True])` | — |
| `test_agent_routing_ignores_closed_work_and_closed_capacity` | *(async)* `(db_session, profile_factory, team_member_factory)` | — | — |
| `close_as_operator` | *(async)* `(iteration_id, *, closure = False)` | — | — |
| `test_released_hours_count_remaining_dates_of_rows_above_zero` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, today, percent, adjusted, expected)` | `@database_engines`, `@pytest.mark.parametrize(('today', 'percent', 'adjusted', 'expected'), [pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 100, None, 72.0, id='full-row-nine-days-left'), pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 50, None, 36.0, id='half-row-nine-days-left'), pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 0, None, 0.0, id='row-at-zero'), pytest.param(datetime(2027, 1, 5, 12, tzinfo=UTC), 100, 0, 0.0, id='row-adjusted-to-zero-on-remaining-days'), pytest.param(datetime(2027, 1, 18, 12, tzinfo=UTC), 100, None, 0.0, id='close-after-end-date')])` | — |
| `test_closure_read_lists_released_hours_per_row_adding_up_to_the_total` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `overallocation` | *(async)* `(api, iteration_id)` | — | — |
| `test_overallocation_offers_closing_an_iteration_whose_work_is_all_terminal` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_finished_iteration_is_not_offered_when_every_conflict_date_has_passed` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_iteration_with_open_or_no_work_is_never_offered_for_closing` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, remaining)` | `@database_engines`, `@pytest.mark.parametrize('remaining', ['planned', 'active', 'resolved', 'postponed', None])` | — |
| `iteration_read` | *(async)* `(api, iteration_id)` | — | — |
| `test_iteration_read_and_planning_readiness_report_the_same_released_hours` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_missing_released_hours_on_a_closed_iteration_reads_as_unknown_in_both_reads` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
