# test_rebaseline_reason_preview Module

**Path:** `backend/tests/test_rebaseline_reason_preview.py`

## Description

A schedule preview that carries a rebaseline reason names the commitment findings the apply would give.

The person of most plans works half days in two projects' iterations: 4 productive hours a day in each,
8 together. "Today" is Monday 2027-01-04. Work already committed for Monday moves to Tuesday, because new
work with a higher priority takes Monday; whether that is refused depends on the reason and on the day it
moves to.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.authority` | `Authority` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.database` | `Base` |
| `app.main` | `app` |
| `app.models.agent` | `AgentTaskAssignment` |
| `app.models.capacity` | `PlanningState` |
| `app.models.identity` | `ProjectMembership`, `WorkspaceMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.recovery` | `TaskScheduleBaseline` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMemberCapacityAdjustment` |
| `app.services` | `work_metrics` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.identity_service` | `IdentityService` |
| `app.services.scheduler_service` | `SchedulerService` |
| `asyncio` | `asyncio` |
| `collections` | `namedtuple` |
| `datetime` | `UTC`, `date`, `datetime`, `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `logging` | `logging` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_capacity_adjustments` | `FIRST`, `SECOND`, `THIRD`, `shared_person` |
| `tests.test_iteration_date_move` | `ADMIN`, `managed` |
| `tests.test_publish_over_existing_commitment` | `commitment_issues`, `committed`, `new_work` |
| `tests.test_review_provenance` | `database_engines` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_rebaseline_reason_preview.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_rebaseline_reason_preview.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (23) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `fixed_working_date` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `planned` | `(row, project, title, hours, *, priority = 1)` | — | — |
| `moving` | `(row, project, title = 'Own', day = FIRST)` | — | Planned work committed for ``day`` that gives way to work with a higher priority. |
| `half_days` | *(async)* `(db, db_session_factory, monkeypatch, profile_factory, team_member_factory, percent = 50)` | — | — |
| `moving_plan` | `(plan, tuesday = 0)` | — | Own work moves from Monday to Tuesday; the other iteration fills Monday and ``tuesday`` hours of Tuesday. |
| `join` | *(async)* `(db, actor_factory, memberships)` | — | An agent that plans, with the given role in each project; ``AGENT`` holds its key. |
| `client` | `(headers = OPERATOR)` | — | — |
| `revisions` | *(async)* `(db_session_factory, iteration_id)` | — | — |
| `ask` | *(async)* `(db_session_factory, iteration_id, *, headers = OPERATOR, **body)` | — | The preview and then the apply of one plan at its current revisions. |
| `named` | `(issues)` | — | Which tasks hold which days, for each commitment finding. |
| `agreed` | `(preview, apply)` | — | The commitment findings both name, after comparing them as whole objects. |
| `baselines` | *(async)* `(db_session_factory)` | — | Each task's commitment, and the number of saved baselines. |
| `introduce` | *(async)* `(iteration_id, headers = OPERATOR)` | — | One read by the caller: the first request of an identity records it, later ones do not. |
| `database_rows` | *(async)* `(db_session_factory)` | — | Every row of every table, without the caller's own last-seen time. |
| `test_a_reason_releases_the_days_own_commitments_leave` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, body, lent)` | `@database_engines`, `@pytest.mark.parametrize('body', [{}, {'rebaseline_reason': None}, {'rebaseline_reason': REASON}], ids=['omitted', 'null', 'reason'])`, `@pytest.mark.parametrize('lent', [False, True], ids=['half-day-row', 'zero-row-with-lent-dates'])` | — |
| `test_a_reason_can_move_the_overflow_to_a_day_another_iteration_fills` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_a_reason_leaves_the_overflow_another_projects_commitment_causes` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_a_reason_replaces_only_commitments_this_run_dates` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, where, status, moved_to, state, remains)` | `@database_engines`, `@pytest.mark.parametrize('where, status, moved_to, state, remains', [('here', 'active', FRIDAY, None, False), ('here', 'resolved', FRIDAY, None, False), ('here', 'resolved', FIRST, None, True), ('elsewhere', 'resolved', FRIDAY, None, True), ('here', 'active', FRIDAY, 'blocked', True), ('here', 'planned', FRIDAY, 'not placed', True), ('here', 'closed', FRIDAY, None, False), ('here', 'postponed', FRIDAY, None, False)])` | — |
| `test_a_reason_keeps_the_advice_on_an_overflow_the_plan_does_not_add_to` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
| `test_a_reason_removes_no_other_blocking_finding` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, code)` | `@database_engines`, `@pytest.mark.parametrize('code', ['shared_capacity_overallocated', 'schedule_outside_allocation', 'future_capacity_issue'])` | — |
| `test_a_preview_with_changes_agrees_with_saving_them_and_then_applying` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, reason)` | `@database_engines`, `@pytest.mark.parametrize('reason', [None, REASON])` | — |
| `test_a_reason_that_is_too_short_is_refused_alike_whatever_the_plan` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, reason, work)` | `@database_engines`, `@pytest.mark.parametrize('reason', ['1234567', '  1234567  ', ' ' * 12, ''])`, `@pytest.mark.parametrize('work', ['moving', 'first commitment', 'none'])` | — |
| `test_eight_characters_are_enough_and_the_text_is_stored_as_given` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, reason)` | `@database_engines`, `@pytest.mark.parametrize('reason', ['12345678', '  12345678  '])` | — |
| `test_a_reason_with_nothing_to_commit_again_changes_no_finding` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, work)` | `@database_engines`, `@pytest.mark.parametrize('work', [False, True], ids=['no-tasks', 'first-commitments'])` | — |
| `test_who_may_not_commit_a_task_may_not_preview_it_with_a_reason` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, here, there, never_committed, reason, statuses)` | `@database_engines`, `@pytest.mark.parametrize('here, there, never_committed, reason, statuses', [('viewer', 'viewer', False, REASON, (403, 403)), ('viewer', 'viewer', False, None, (403, 403)), ('manager', 'viewer', False, REASON, (403, 403)), ('manager', 'viewer', False, None, (200, 200)), ('manager', 'manager', False, REASON, (200, 200)), ('manager', 'viewer', True, None, (200, 403))])` | — |
| `test_a_calculated_value_of_a_task_the_caller_only_reads_is_never_applied` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, reason, statuses)` | `@database_engines`, `@pytest.mark.parametrize('reason, statuses', [(None, (200, 403)), (REASON, (403, 403))])` | — |
| `test_a_reason_reveals_nothing_of_a_project_the_caller_cannot_read` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch)` | `@database_engines` | — |
| `test_the_planner_tools_take_no_reason_and_save_no_commitment` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, transport)` | `@database_engines`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_a_plan_that_changed_since_the_preview_is_refused_before_the_reason_is_read` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, cause, code)` | `@database_engines`, `@pytest.mark.parametrize('cause, code', [('other publish', 'planning_version_conflict'), ('task here', 'iteration_version_conflict')])` | — |
| `test_a_preview_waits_for_an_open_publish_and_counts_its_commitments` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch, fenced)` | `@database_engines`, `@pytest.mark.parametrize('fenced', [True, False], ids=['first-revisions', 'no-revisions'])` | — |
| `test_the_first_of_two_causes_answers` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, cause, reason, caller, preview_answer, apply_answer)` | `@database_engines`, `@pytest.mark.parametrize('cause, reason, caller, preview_answer, apply_answer', [('stale', 'short', 'operator', (409, 'iteration_version_conflict'), (409, 'iteration_version_conflict')), ('closed', 'short', 'operator', (409, 'iteration_closed'), (409, 'iteration_closed')), ('overallocated', 'short', 'operator', (400, None), (400, None)), ('overflow', 'short', 'reads the other project', (400, None), (400, None)), ('overallocated', REASON, 'reads the other project', (403, 'permission_denied'), (409, 'shared_capacity_overallocated')), ('outside', REASON, 'reads the other project', (403, 'permission_denied'), (409, 'schedule_outside_allocation')), ('overflow', REASON, 'reads the other project', (403, 'permission_denied'), (403, 'permission_denied')), ('overflow', 'short', 'reads this project', (403, 'permission_denied'), (403, 'permission_denied')), ('overflow of a first commitment', None, 'reads the other project', (200, None), (403, 'permission_denied'))])` | — |
| `test_a_preview_with_a_reason_leaves_every_table_and_the_log_as_they_were` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch, caplog, outcome, changed)` | `@database_engines`, `@pytest.mark.parametrize('changed', [False, True], ids=['plain', 'with-changes'])`, `@pytest.mark.parametrize('outcome', ['clean', 'overflow', 'short', 'forbidden', 'stale', 'uncovered year', 'queued work'])` | — |
| `test_the_calculation_of_a_preview_saves_no_commitment_even_before_its_rollback` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch)` | `@database_engines` | — |
