# test_iteration_saved_work_server Module

**Path:** `backend/tests/test_iteration_saved_work_server.py`

## Description

Resume saved work on the real application, on SQLite and PostgreSQL.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `digest` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentRun`, `AgentTaskAssignment` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeam`, `OperatingTeamMember` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.services.review_provenance` | `prospective_review_history` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date`, `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `delete`, `select`, `update` |
| `tests.support.live_saved_work` | `KIND`, `REPO`, `SKILL`, `URL`, `live_world` |
| `tests.support.saved_work` | `said` |
| `tests.test_iteration_publish` | `qualification_store` |
| `tests.test_iteration_release` | `git` |
| `tests.test_pm_harnesses_and_ownership` | `DATABASES` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_saved_work_server.py"]
    n1 --> n0
    click n1 "../modules/test_iteration_saved_work_server.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys)` | `@pytest.fixture` | — |
| `recorded` | *(async)* `(world, row)` | — | Each value of a row next to the record that it names. |
| `test_another_tasks_branch_and_draft_stay_as_they_are` | *(async)* `(world)` | — | The attempt never pushed. Another branch ends at the saved commit and is at the remote with its own draft. |
| `test_a_draft_of_a_subtask_in_another_iteration_is_known` | *(async)* `(world)` | — | The project's own task list shows what other tasks link, at any depth and in any iteration. |
| `test_a_decision_that_is_no_longer_authorized_writes_nothing` | *(async)* `(world)` | — | — |
| `test_a_decision_for_a_task_that_does_not_exist_is_dropped` | *(async)* `(world)` | — | — |
| `test_a_decision_resumes_the_attempt_once` | *(async)* `(world)` | — | — |
| `test_both_runs_stay_visible_until_the_acceptance` | *(async)* `(world)` | — | The target moves, another task waits for this one, and the new attempt delivers through `run`. |
| `test_a_lost_answer_of_the_reviewer_repeats_nothing` | *(async)* `(world, name, path)` | `@pytest.mark.parametrize('name,path', [('verdict', 'verdict'), ('closure', 'merge-close')])` | — |
| `test_each_write_is_read_back_after_a_lost_answer` | *(async)* `(world, name, committed)` | `@pytest.mark.parametrize('name,committed', [('requeue', False), ('requeue', True), ('routing-assessment', False), ('routing-assessment', True), ('routing-preview', False), ('routing-preview', True)])` | — |
| `test_two_hosts_make_one_requeue` | *(async)* `(world, moment)` | `@pytest.mark.parametrize('moment', ['before the check', 'before the request'])` | — |
| `test_a_used_decision_follows_the_new_attempt` | *(async)* `(world)` | — | — |
| `test_an_unstarted_assignment_that_is_released_waits_again` | *(async)* `(world)` | — | — |
| `test_an_assignment_that_stays_startable_is_assessed_by_the_pm` | *(async)* `(world)` | — | — |
| `test_a_requeue_by_hand_is_left_to_the_pm` | *(async)* `(world)` | — | — |
| `test_a_recovery_assignment_made_by_hand_is_not_published` | *(async)* `(world)` | — | Such an assignment has no requeue record. A requeue by hand gives it one. |
| `test_an_assignment_that_waits_names_the_cause` | *(async)* `(world)` | — | — |
| `test_a_preview_that_stays_refused_is_asked_for_three_times` | *(async)* `(world)` | — | — |
| `test_a_missing_skill_is_named_and_asked_again` | *(async)* `(world)` | — | — |
| `test_a_refused_assessment_leaves_the_assignment` | *(async)* `(world, status, action, owner)` | `@pytest.mark.parametrize('status,action,owner', [(409, 'refresh_assessment', 'pm'), (403, 'check_access', 'operator')])` | — |
| `test_a_worker_that_begins_early_is_named` | *(async)* `(world)` | — | — |
| `test_a_change_of_the_work_ends_the_estimate` | *(async)* `(world, change)` | `@pytest.mark.parametrize('change', ['brief', 'prerequisite'])` | — |
| `test_a_reviewer_who_cannot_review_holds` | *(async)* `(world, case, action)` | `@pytest.mark.parametrize('case,action', [('away', 'reconnect_runtime'), ('skill', 'check_independent_reviewer'), ('contributor', 'check_routing_independence'), ('other reviewer', 'check_routing_independence')])` | — |
| `test_a_limit_names_its_end_or_a_new_reading` | *(async)* `(world, facts, at)` | `@pytest.mark.parametrize('facts,at', [({'available_units': '0', 'observation': {'state': 'exhausted', 'expires_at': '2099-01-05T00:00:00Z'}}, '2099-01-05T00:00:00Z'), ({'observation': {'state': 'paused', 'expires_at': '2099-01-02T00:00:00Z'}}, '2099-01-02T00:00:00Z'), ({'observation': {'state': 'reset', 'expires_at': None, 'next_action': 'report_reading'}}, None)], ids=['week', 'session', 'after a session'])` | — |
| `test_an_attempt_without_proven_work_names_who_acts` | *(async)* `(world, case, action)` | `@pytest.mark.parametrize('case,action', [('lease ended', 'release_attempt'), ('sealed', 'release_attempt'), ('sealed, lease ended', 'release_attempt'), ('released', 'requeue_by_hand'), ('ended by the worker', 'requeue_by_hand')])` | — |
| `accepted_prerequisite` | *(async)* `(world, *, merged)` | — | A task that an independent reviewer accepted, with a pull request that the provider merged or did not. |
| `test_prerequisites_hold_until_they_are_done` | *(async)* `(world, case, held)` | `@pytest.mark.parametrize('case,held', [('active', True), ('resolved', False), ('closed', False), ('not merged', True), ('merged', False)])` | — |
| `saved_before` | *(async)* `(world)` | — | The attempt began before the iteration required merged prerequisites. |
| `test_the_other_checks_of_a_new_assignment` | *(async)* `(world, case, action, owner)` | `@pytest.mark.parametrize('case,action,owner', [('approval', 'await_owner_approval', 'owner'), ('assessment', 'refresh_assessment', 'pm'), ('risk', 'review_plan', 'pm'), ('worker busy', 'finish_current_work', 'worker'), ('another worker busy', None, None)])` | — |
| `test_work_that_was_stopped` | *(async)* `(world, state)` | `@pytest.mark.parametrize('state', ['blocked', 'postponed', 'canceled'])` | — |
| `test_a_new_process_needs_no_conversation` | *(async)* `(world)` | — | — |
| `test_another_worker_needs_a_new_plan_and_a_new_decision` | *(async)* `(world)` | — | — |
| `test_the_first_author_does_not_review_the_work_of_the_second` | *(async)* `(world)` | — | — |
| `test_lost_permissions_stop_the_next_write` | *(async)* `(world)` | — | — |
