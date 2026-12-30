# test_start_without_dates Module

**Path:** `backend/tests/test_start_without_dates.py`

## Description

A start refused for a missing date says what to do next, as far as cheap facts can tell.

The plans are those of ``test_rebaseline_reason_preview``: one person works half days in two projects'
iterations, and "today" is Monday 2027-01-04. ``New`` is the unscheduled task whose start is asked for;
``Waiter`` waits for it from the backlog, so that ``New`` is its root blocker.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.commands` | `PlanningConflict`, `command_transaction` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentTaskAssignment` |
| `app.models.identity` | `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.schemas.task` | `TaskBulkOperationRequest` |
| `app.services` | `work_metrics` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.pm_ownership_service` | `PMOwnership` |
| `app.services.scheduler_service` | `SchedulerService` |
| `app.services.task_bulk_operation_service` | `TaskBulkOperationService` |
| `app.services.task_root_blocker_service` | `TaskRootBlockerService` |
| `app.services.task_service` | `TaskService` |
| `app.services.task_status_service` | `schedule_refusal` |
| `dataclasses` | `replace` |
| `datetime` | `date`, `datetime`, `UTC` |
| `pytest` | `pytest` |
| `sqlalchemy` | `event`, `select` |
| `tests.test_capacity_adjustments` | `FIRST`, `SECOND` |
| `tests.test_iteration_date_move` | `human` |
| `tests.test_publish_over_existing_commitment` | `committed` |
| `tests.test_rebaseline_reason_preview` | `AGENT`, `OPERATOR`, `REASON`, `ask`, `client`, `database_rows`, `half_days`, `introduce`, `join`, `moving_plan`, `planned`, `revisions` |
| `tests.test_review_provenance` | `database_engines` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_start_without_dates.py"]
    n1 --> n0
    click n1 "../modules/test_start_without_dates.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (24) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [World](../entities/test_start_without_dates_World.md) | 125 | — | One plan, the task in question, and the task waiting for it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `fixed_working_date` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `words` | `(*names, language)` | — | — |
| `ask_with` | `(*steps, language)` | — | — |
| `speak` | `(monkeypatch, language)` | — | — |
| `world` | `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@pytest.fixture` | — |
| `says` | `(*names)` | — | — |
| `own_commitment` | `(world, hours = 4, title = 'Own', day = FIRST, **changes)` | — | — |
| `test_a_reason_is_named_only_where_plan_could_use_one` | *(async)* `(world, state, rebaseline)` | `@database_engines`, `@pytest.mark.parametrize('state, rebaseline', [('no commitment', False), ('releasable', True), ('blocked', False), ('deferred', False), ('summary', False), ('canceled', False), ('other iteration', False), ('over capacity', False)])` | — |
| `test_missing_inputs_are_named_to_whoever_can_give_them` | *(async)* `(world, missing)` | `@database_engines`, `@pytest.mark.parametrize('missing', list(MISSING))` | — |
| `shared_reason` | `(language)` | — | The reason as someone reads it who has no role in the other project: its iteration is not named. |
| `blocked_world` | *(async)* `(world, monkeypatch, cause)` | — | — |
| `blocker_words` | `(said, language, *, then)` | — | The reasons between the fixed beginning and what follows them. |
| `test_a_refused_schedule_is_named_and_no_reason_is_offered` | *(async)* `(world, monkeypatch, cause)` | `@database_engines`, `@pytest.mark.parametrize('cause', ['overallocation', 'calendar', 'profile', 'quota'])` | — |
| `test_a_refused_schedule_and_missing_inputs_are_said_together` | *(async)* `(world, monkeypatch)` | `@database_engines` | — |
| `test_three_steps_are_listed_for_someone_who_can_do_none` | *(async)* `(world, monkeypatch)` | `@database_engines` | — |
| `test_a_capacity_check_that_is_refused_offers_no_reason` | *(async)* `(world, monkeypatch)` | `@database_engines` | — |
| `test_editing_one_project_of_two_is_not_enough` | *(async)* `(world, db_session_factory, actor_factory, db_session)` | `@database_engines` | — |
| `test_reading_every_project_is_needed_and_editing_each_the_apply_may_write` | *(async)* `(world)` | `@database_engines` | Running committed work is written by a reason only: without the right to edit it the reason goes unsaid. |
| `plan_answers` | *(async)* `(api, scene, **extra)` | — | The status codes of the preview and then the apply of the task's iteration over the real routes. |
| `test_an_apply_that_needs_a_reason_names_it_only_to_who_may_give_it` | *(async)* `(world, db_session, there, named, without, with_one)` | `@database_engines`, `@pytest.mark.parametrize('there, named, without, with_one', [('viewer', ('L', 'G'), (200, 409), (403, 403)), ('editor', ('L', 'G', 'R'), (200, 409), (200, 200))])` | Plan asks for a reason here. A reader of the running work's project is not told of one, and Plan's own answer |
| `test_an_agent_is_told_to_apply_only_with_the_right_to_edit_the_iterations_project` | *(async)* `(world, db_session, db_session_factory, actor_factory, there, named, answer)` | `@database_engines`, `@pytest.mark.parametrize('there, named, answer', [('executor', 'A', 403), ('editor', 'G', 200)])` | The iteration belongs to a project other than the task's: the agent's own preview needs the right there. |
| `waiting_work` | `(row, project, day = AHEAD, **changes)` | — | Planned work with a saved commitment on ``day``, or with no date and none when ``day`` is None. |
| `never_committed` | `(task)` | — | — |
| `running` | `(row, project, day = AHEAD, status = 'active', **changes)` | — | Started work with a saved commitment on ``day``. |
| `parent_of` | `(row, project, *children, dates = (None, None), **changes)` | — | A closed summary with the given stored dates over ``children``. |
| `closed_child` | `(row, project, day = AHEAD, **changes)` | — | — |
| `outcome` | *(async)* `(scene, authority, *, apply, reason = None)` | — | The real preview or apply of the iteration for this caller, rolled back. |
| `test_the_next_step_never_leads_into_a_permission_refusal` | *(async)* `(world, db_session, actor_factory, monkeypatch, case)` | `@database_engines`, `@pytest.mark.parametrize('case', THERE)` | — |
| `test_an_agent_schedules_only_with_planning_write` | *(async)* `(world, source)` | `@database_engines`, `@pytest.mark.parametrize('source', ['mcp', 'agent_rest'])` | — |
| `test_the_task_actions_of_an_agent_carry_the_next_step_over_rest_and_mcp` | *(async)* `(world, db_session, db_session_factory, actor_factory, monkeypatch)` | `@database_engines` | — |
| `test_local_people_and_operators_schedule_and_an_observer_asks` | *(async)* `(world)` | `@database_engines` | — |
| `test_one_date_alone_is_still_a_missing_date` | *(async)* `(world, dates)` | `@database_engines`, `@pytest.mark.parametrize('dates', [{'start_date': FIRST}, {'end_date': FIRST}], ids=['start only', 'end only'])` | — |
| `test_backlog_work_is_to_be_added_to_an_iteration` | *(async)* `(world, monkeypatch)` | `@database_engines` | — |
| `test_a_closed_iteration_keeps_its_words_and_its_root_blocker_says_where_to_go` | *(async)* `(world, monkeypatch)` | `@database_engines` | — |
| `test_a_schedule_that_gives_no_dates_still_leads_to_plan` | *(async)* `(world, db_session_factory, cause)` | `@database_engines`, `@pytest.mark.parametrize('cause', ['row of another iteration', 'earliest start after the end'])` | — |
| `test_a_root_blocker_is_judged_by_its_own_project_and_iteration` | *(async)* `(world)` | `@database_engines` | — |
| `held` | *(async)* `(scene, cause)` | — | ``New`` without dates, held by ``cause``. |
| `started` | *(async)* `(api, scene, task_ids, *, dry_run = True)` | — | — |
| `alone` | *(async)* `(api, scene, task_id)` | — | — |
| `test_a_bulk_start_holds_a_task_for_the_reason_its_single_start_gives` | *(async)* `(world, monkeypatch, cause)` | `@database_engines`, `@pytest.mark.parametrize('cause', CAUSES)` | — |
| `test_a_bulk_start_holds_a_task_from_someone_who_may_not_execute` | *(async)* `(world, db_session)` | `@database_engines` | — |
| `test_a_bulk_start_of_several_tasks_names_each_and_saves_nothing` | *(async)* `(world, db_session_factory)` | `@database_engines` | — |
| `test_the_reason_sentence_against_the_rule_of_plan` | *(async)* `(world, db_session_factory, case)` | `@database_engines`, `@pytest.mark.parametrize('case', ['fits beside', 'overflow not increased', 'overflow added'])` | — |
| `test_dated_and_manual_work_starts_as_before` | *(async)* `(world, db_session)` | `@database_engines` | — |
| `test_a_refusal_reads_one_statement_calculates_nothing_and_writes_nothing` | *(async)* `(world, db_session_factory, monkeypatch)` | `@database_engines` | — |
