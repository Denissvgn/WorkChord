# test_row_lock_races Module

**Path:** `backend/tests/test_row_lock_races.py`

## Description

Usage reports, comments, time entries and worker events beside planning and work commands on the same task.

Every pair is sent one after the other in both orders, and then raced with the first request stopped at each kind
of lock. A race must end as one of the two orders does: the same answers, the same saved rows, no deadlock.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `plan_lock_round` |
| `app.config` | `get_settings` |
| `app.database` | `Base` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun` |
| `app.models.execution_usage` | `ExecutionUsageRecord` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `IdentitySubject`, `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeam`, `OperatingTeamMember` |
| `app.models.project` | `Initiative`, `Project` |
| `app.models.task` | `Task` |
| `app.models.user_session` | `UserSession` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.identity_service` | `digest` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `contextlib` | `asynccontextmanager` |
| `datetime` | `timedelta` |
| `hashlib` | `hashlib` |
| `hmac` | `hmac` |
| `httpx` | `httpx` |
| `itertools` | `product` |
| `json` | `json` |
| `psycopg` | `psycopg` |
| `pytest` | `pytest` |
| `re` | `re` |
| `sqlalchemy` | `event`, `select`, `text`, `update` |
| `sqlalchemy.util` | `await_only` |
| `tests.support.lock_races` | `LIMIT`, `LOCKING_READ`, `WHO`, `RawTransaction`, `answer`, `prepared`, `stop_after_a_given_back_round`, `until_waiting`, `waiting` |
| `tests.test_github_reconciliation` | `_delivery_payload` |
| `tests.test_live_attempt_updates` | `DISPATCH`, `NEW`, `OPERATOR_KEY`, `OTHER_BRIEF`, `PULL`, `RENEW`, `SUBMIT`, `attempt`, `db_session_factory` |
| `tests.test_review_provenance_transports` | `databases` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_row_lock_races.py"]
    n1 --> n0
    click n1 "../modules/test_row_lock_races.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(request, attempt, db_session, monkeypatch)` | `@pytest.fixture` | An open attempt with a recorded pull request head, a person who may write, and copies of its database. |
| `arrange` | *(async)* `(work, place)` | — | The rest of the world: a person, a second iteration, and where the task is. |
| `requests` | `(work, scene)` | — | Every request of this module by name, on the routes that agents and people use. |
| `race_all` | *(async)* `(world, place, name, others)` | — | — |
| `test_a_race_ends_like_one_of_the_two_orders` | *(async)* `(world, place, name, others)` | `@postgresql`, `@pytest.mark.parametrize('place,name,others', [('iteration', 'report', ['submit', 'brief', 'webhook', 'dispatch']), ('iteration', 'run_event', ['renew']), ('iteration', 'session', ['submit', 'delete_iteration']), ('iteration', 'progress', ['postpone']), ('iteration', 'blocker', ['dispatch']), ('backlog', 'report', ['brief']), ('backlog', 'comment', ['brief']), ('backlog', 'time', ['brief']), ('backlog', 'progress', ['webhook']), ('team', 'progress', ['assign']), ('team', 'report', ['create']), ('ended', 'report', ['delete_project']), ('ended_backlog', 'report', ['delete_task'])], ids=lambda value: value if isinstance(value, str) else '+'.join(value))` | — |
| `test_a_race_on_sqlite_ends_like_one_of_the_two_orders` | *(async)* `(world, name)` | `@pytest.mark.sqlite`, `@pytest.mark.parametrize('name', ['report', 'comment', 'progress'])` | — |
| `test_a_report_a_run_event_and_a_dispatch_do_not_wait_for_each_other_in_a_circle` | *(async)* `(world)` | `@postgresql` | — |
| `test_a_report_for_a_task_that_moves_while_it_waits` | *(async)* `(world)` | `@postgresql` | — |
| `test_a_correction_after_the_task_moved_waits_without_holding_an_iteration` | *(async)* `(world)` | `@postgresql` | — |
| `test_a_round_waits_for_its_first_row_only` | `()` | — | Every task and record iteration, and every row that can have been busy, 3 being no iteration of the round. |
| `change` | *(async)* `(scene, method, path, body)` | — | A planning command of the operator for the task as it is now. |
| `moved_after_a_report` | *(async)* `(scene)` | — | The first report is saved in the first iteration, then the task moves to the second. Returns the correction. |
| `both_reports` | `(scene)` | — | — |
| `test_a_correction_that_found_the_task_busy_and_then_needs_one_iteration` | *(async)* `(world, place)` | `@postgresql`, `@pytest.mark.parametrize('place', ['first iteration', 'backlog'])` | The task leaves the second iteration while the correction holds nothing. It is then held at each later lock. |
| `test_a_correction_over_two_iterations_that_finds_the_task_busy` | *(async)* `(world)` | `@postgresql` | — |
| `test_a_correction_for_a_backlog_task_beside_a_merge_that_also_names_a_later_task` | *(async)* `(world)` | `@postgresql` | — |
| `test_a_report_for_a_task_that_leaves_its_only_iteration_while_it_waits` | *(async)* `(world)` | `@postgresql` | — |
| `test_what_a_worker_sends_does_not_wait_for_a_plan_it_does_not_name` | *(async)* `(world)` | `@postgresql` | A brief change is stopped with its locks. Nothing here waits for it, so everything answers meanwhile. |
| `test_recording_that_an_agent_was_seen_holds_no_lock` | *(async)* `(world, monkeypatch, name)` | `@postgresql`, `@pytest.mark.parametrize('name', ['report', 'progress'])` | The agent's next request comes when it was not seen for a while and its submission holds the task. |
| `held_after_its_lock` | *(async)* `(engine, send, table, probe)` | — | Stop a request right after its first locking read of ``table`` and try ``probe`` on another connection. |
| `test_a_command_that_locks_a_run_came_to_the_table_first` | *(async)* `(world, name)` | `@postgresql`, `@pytest.mark.parametrize('name', ['run end', 'first session', 'further session'])` | A dispatch locks the whole table against writers, so it must not get it while this command holds a run. |
| `test_a_planning_command_lets_others_keep_a_profile_of_the_team_too` | *(async)* `(world)` | `@postgresql` | — |
| `test_mapping_a_team_lets_new_rows_name_the_scope` | *(async)* `(world, kind)` | `@postgresql`, `@pytest.mark.parametrize('kind', ['projects', 'initiatives'])` | — |
| `test_a_refused_report_keeps_only_that_its_agent_came` | *(async)* `(world)` | `@databases` | The first contact of an agent is saved on its own: when it was seen, and the principal that the refusal names. |
| `test_a_deletion_leaves_the_run_without_its_task` | *(async)* `(world, place, name)` | `@databases`, `@pytest.mark.parametrize('place,name', [('iteration', 'delete_iteration'), ('ended_backlog', 'delete_task')])` | — |
| `test_a_report_sent_again_is_counted_once` | *(async)* `(world)` | `@databases` | — |
