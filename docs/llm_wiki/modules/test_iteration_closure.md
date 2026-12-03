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
| `app.models.iteration` | `Iteration`, `Iteration` |
| `app.models.recovery` | `TaskScheduleBaseline` |
| `app.models.task` | `Task` |
| `app.models.task_replacement` | `TaskReplacement` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.models.team_member` | `TeamMemberCapacityAdjustment` |
| `app.services` | `work_metrics` |
| `app.services.agent_routing_service` | `AgentRoutingService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.scheduler_service` | `IncrementalScheduler`, `SchedulerService`, `IncrementalScheduler`, `SchedulerService` |
| `app.services.team_service` | `TeamService` |
| `asyncio` | `asyncio` |
| `datetime` | `UTC`, `datetime` |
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
| Outbound | `backend` (19) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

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
