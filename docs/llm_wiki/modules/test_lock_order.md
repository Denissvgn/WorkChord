# test_lock_order Module

**Path:** `backend/tests/test_lock_order.py`

## Description

The check of tests/support/lock_order.py finds a wrong order, names the route, and leaves right orders alone.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentRunEvent`, `AgentTaskAssignment` |
| `app.models.capacity` | `PlanningState` |
| `app.models.execution_usage` | `ExecutionUsageRecord` |
| `app.models.identity` | `CommandAudit` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.services.agent_service` | `hash_api_key` |
| `asyncio` | `asyncio` |
| `fastapi` | `APIRouter`, `BackgroundTasks`, `Depends`, `FastAPI`, `HTTPException` |
| `fastapi.responses` | `StreamingResponse` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `delete`, `select`, `update` |
| `sqlalchemy.exc` | `PendingRollbackError` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `tests.support` | `lock_order` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |
| `tests.support.lock_order` | `APPLICATION`, `ITERATION_AFTER_TASK`, `NOT_COUNTED`, `PLANNING_AFTER_TASK`, `PROJECT_AFTER_TASK`, `PROJECT_BEFORE_TASK`, `RUN_AFTER_UPDATE`, `TASK_AFTER_HIGHER_TASK`, `TASK_AFTER_HOLDER` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_lock_order.py"]
    n1 --> n0
    click n1 "../modules/test_lock_order.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `rows` | *(async)* `(db_session, task_factory)` | `@pytest.fixture` | — |
| `findings` | *(async)* `(db_session, rows, steps, *, route = True)` | — | — |
| `test_a_right_order_is_left_alone` | *(async)* `(db_session, rows, steps)` | `@both_databases`, `@pytest.mark.parametrize('steps', [['planning', 'iteration', 'task'], ['iteration key share', 'task', 'names both'], ['task', 'names the project'], ['task', 'commit', 'iteration'], ['planning', 'task write', 'project for no key update'], ['planning', 'iteration', 'iteration 2', 'task write', 'iteration'], ['task', 'agent', 'run', 'run write'], ['task write', 'run detach'], ['task', 'run'], ['task for update', 'agent for update', 'new run'], ['task', 'iteration nowait'], ['task', 'iteration nowait', 'iteration'], ['task', 'agent', 'task write'], ['agent share', 'task'], ['agent key share', 'task'], ['agent', 'task key share'], ['planning', 'iteration', 'agent', 'task write'], ['agent', 'task nowait'], ['agent given back', 'task'], ['task', 'second task'], ['planning', 'iteration', 'second task', 'task'], ['second task', 'task nowait']], ids='+'.join)` | — |
| `test_a_wrong_order_is_found_and_names_the_route` | *(async)* `(db_session, rows, steps, rule, row)` | `@both_databases`, `@pytest.mark.parametrize('steps,rule,row', [(['task', 'names both'], ITERATION_AFTER_TASK, 'iterations'), (['task', 'planning'], PLANNING_AFTER_TASK, 'planning_state'), (['planning', 'task write', 'iteration'], ITERATION_AFTER_TASK, 'iterations'), (['project for update', 'task'], PROJECT_BEFORE_TASK, 'projects'), (['task', 'project for share'], PROJECT_AFTER_TASK, 'projects'), (['task for update', 'run'], RUN_AFTER_UPDATE, 'agent_runs'), (['agent for update', 'run write'], RUN_AFTER_UPDATE, 'agent_runs'), (['planning', 'iteration', 'task for update', 'run detach'], RUN_AFTER_UPDATE, 'agent_runs'), (['task for update', 'run delete'], RUN_AFTER_UPDATE, 'agent_runs'), (['task for update', 'names the run'], RUN_AFTER_UPDATE, 'agent_runs'), (['agent for update', 'names the run'], RUN_AFTER_UPDATE, 'agent_runs'), (['planning', 'task for update', 'run'], RUN_AFTER_UPDATE, 'agent_runs'), (['task delete', 'run'], RUN_AFTER_UPDATE, 'agent_runs'), (['task', 'iteration nowait', 'iteration 2'], ITERATION_AFTER_TASK, 'iterations'), (['task nowait', 'iteration'], ITERATION_AFTER_TASK, 'iterations'), (['task for update nowait', 'run'], RUN_AFTER_UPDATE, 'agent_runs'), (['agent', 'task'], TASK_AFTER_HOLDER, 'tasks'), (['agent for update', 'task write'], TASK_AFTER_HOLDER, 'tasks'), (['run', 'task for update'], TASK_AFTER_HOLDER, 'tasks'), (['run', 'task for update', 'run write'], TASK_AFTER_HOLDER, 'tasks'), (['run', 'task write'], TASK_AFTER_HOLDER, 'tasks'), (['assignment for update', 'task write'], TASK_AFTER_HOLDER, 'tasks'), (['task key share', 'agent', 'task write'], TASK_AFTER_HOLDER, 'tasks'), (['task share', 'agent', 'task write'], TASK_AFTER_HOLDER, 'tasks'), (['planning', 'agent', 'task write'], TASK_AFTER_HOLDER, 'tasks'), (['planning', 'iteration', 'agent', 'write of a backlog task'], TASK_AFTER_HOLDER, 'tasks'), (['planning', 'iteration', 'agent', 'write of a task elsewhere'], TASK_AFTER_HOLDER, 'tasks'), (['agent', 'task delete'], TASK_AFTER_HOLDER, 'tasks'), (['agent', 'write by title'], TASK_AFTER_HOLDER, 'tasks'), (['task', 'agent', 'write by title'], TASK_AFTER_HOLDER, 'tasks'), (['agent', 'task given back', 'task write'], TASK_AFTER_HOLDER, 'tasks'), (['second task', 'task'], TASK_AFTER_HIGHER_TASK, 'tasks')], ids=lambda value: '+'.join(value) if isinstance(value, list) else None)` | — |
| `test_rows_that_a_savepoint_gives_back_are_not_held` | *(async)* `(db_session, rows)` | `@both_databases` | — |
| `test_a_row_that_a_savepoint_gives_back_is_late_when_the_request_waits_for_it` | *(async)* `(db_session, rows)` | `@both_databases` | — |
| `test_a_row_that_the_request_created_is_held_by_nobody_else` | *(async)* `(db_session, rows)` | `@both_databases` | — |
| `test_a_lost_connection_ends_like_without_the_check` | *(async)* `(db_session, rows)` | `@both_databases` | — |
| `test_a_known_place_is_known_for_its_own_rule_only` | *(async)* `()` | — | — |
| `own_session` | `(_factory)` | — | — |
| `replaced_session` | `(factory)` | — | — |
| `replaced_session_that_commits_itself` | `(factory)` | — | — |
| `request_findings` | `(rows, db_session_factory, monkeypatch)` | `@pytest.fixture` | The findings of requests to a stand-in route that takes these steps, one request after the other. |
| `test_a_task_that_is_left_to_the_commit_is_late_and_names_the_route` | *(async)* `(request_findings, holder, get_session)` | `@both_databases`, `@pytest.mark.parametrize('get_session', [own_session, replaced_session, replaced_session_that_commits_itself])`, `@pytest.mark.parametrize('holder', ['run', 'agent', 'assignment for update'])` | — |
| `test_a_commit_in_the_right_order_is_left_alone` | *(async)* `(request_findings, requests, get_session)` | `@both_databases`, `@pytest.mark.parametrize('get_session', [own_session, replaced_session, replaced_session_that_commits_itself])`, `@pytest.mark.parametrize('requests', [[['task left']], [['task', 'run', 'task left']], [['agent share', 'task left']], [['task', 'run left']], [['run'], ['task left']], [['run', 'task left', 'refuse'], ['task left']]], ids=lambda requests: ' then '.join(('+'.join(steps) for steps in requests)))` | — |
| `test_a_preview_locks_what_it_gives_back_at_its_end` | *(async)* `(request_findings)` | `@both_databases` | — |
| `test_every_other_moment_of_a_request_counts` | *(async)* `(request_findings, rows, db_session_factory, moment)` | `@both_databases`, `@pytest.mark.parametrize('moment', ['before the route', 'after the route', 'started task', 'second session', 'stream', 'background'])` | — |
| `test_the_sign_in_may_take_only_the_locks_that_are_named` | *(async)* `(request_findings, rows)` | `@both_databases` | — |
| `test_a_lock_that_the_check_would_leave_out_of_a_request_is_found` | *(async)* `(request_findings, monkeypatch)` | `@both_databases` | — |
| `test_the_real_sign_in_takes_exactly_the_locks_that_are_named` | *(async)* `(db_session, db_session_factory, actor_factory, monkeypatch)` | `@both_databases` | — |
