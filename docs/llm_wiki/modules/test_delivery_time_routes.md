# test_delivery_time_routes Module

**Path:** `backend/tests/test_delivery_time_routes.py`

## Description

REST and MCP answer the same about delivery times, to the same people, and a report changes nothing else.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.authority` | `internal_authority` |
| `app.commands` | `command_transaction` |
| `app.database` | `get_db`, `request_command_mode` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.delivery_observation` | `DeliveryObservation` |
| `app.models.execution_usage` | `ExecutionUsageRecord` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.time_entry` | `TimeEntry` |
| `app.models.user_session` | `UserSession` |
| `app.schemas.delivery_time` | `DeliveryStagesWrite`, `DeliveryTimeEntry`, `DeliveryTimeResponse` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.delivery_evidence` | `delivery_evidence` |
| `app.services.delivery_time_service` | `MAX_TASK_REPORT_ENTRIES`, `STAGES_RECORDED`, `DeliveryTimeService` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.identity_service` | `digest` |
| `app.services.task_timeline_service` | `TaskTimelineService` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `contextlib` | `asynccontextmanager`, `nullcontext` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `re` | `re` |
| `sqlalchemy` | `func`, `select`, `text` |
| `sqlalchemy.ext.asyncio` | `async_sessionmaker`, `create_async_engine` |
| `starlette.requests` | `Request` |
| `tests.support.delivery_time_world` | `R1`, `REPO`, `FakeActions`, `World`, `hold`, `job`, `local`, `ranked_waits`, `recorded_delivery`, `stage`, `waits` |
| `tests.support.routes` | `api_mutation_operations` |
| `tests.test_delivery_evidence` | `PM_KEY`, `command`, `pull`, `submission_body`, `team`, `webhook` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_github_reconciliation` | `SHA_A`, `SHA_B`, `github` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_schedule_follows_actual_dates` | `_begin_next`, `_client` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_delivery_time_routes.py"]
    n1 --> n0
    click n1 "../modules/test_delivery_time_routes.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (31) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

> All 31 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `api` | *(async)* `(transport, factory, monkeypatch, *, base = 'https://test')` | `@asynccontextmanager` | One call through REST or MCP: whether it was accepted, and the answer or the refusal's text. |
| `team` | *(async)* `(managed_store)` | `@pytest.fixture` | A task with a worker, a former worker and a PM, beside agents and people who may do less. |
| `events_of` | *(async)* `(factory, task_id)` | — | — |
| `kept` | *(async)* `(factory)` | — | Every column of what a report must leave alone. |
| `names` | `(value)` | — | — |
| `test_a_report_and_the_reads_change_nothing_else` | *(async)* `(team, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_another_client_that_reports_the_same_job_adds_nothing` | *(async)* `(team, monkeypatch)` | — | — |
| `test_agents_report_on_their_own_tasks_and_read_with_a_read_scope` | *(async)* `(team, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_people_read_and_report_within_their_projects` | *(async)* `(team, monkeypatch)` | — | — |
| `test_a_person_outside_the_project_does_not_find_its_iteration` | *(async)* `(team)` | — | — |
| `_write` | `(*entries)` | — | — |
| `test_nothing_private_goes_into_a_report_or_out_of_a_read` | *(async)* `(team, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_a_time_outside_the_calendar_in_utc_is_refused_like_any_wrong_time` | *(async)* `(team, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_a_number_is_no_time` | *(async)* `(team, monkeypatch, transport)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | Read as seconds since 1970 it would be stored as a time that nobody meant. |
| `test_an_attempt_of_another_task_is_refused` | *(async)* `(team, monkeypatch)` | — | — |
| `test_a_task_takes_a_bounded_number_of_entries` | *(async)* `(team, monkeypatch)` | — | — |
| `test_a_known_id_keeps_what_it_was_reported_for` | *(async)* `(team, monkeypatch, change)` | `@pytest.mark.parametrize('change', ['revision', 'stage', 'run_id', 'reason', 'evidence_url'])` | — |
| `test_no_other_task_write_opens_with_the_scopes_that_report_stages` | *(async)* `(team)` | — | Every other write below /tasks still asks an agent for a task or planning write scope. |
| `test_the_timeline_shows_origin_and_numbers_only` | *(async)* `(team, monkeypatch)` | — | — |
| `test_both_databases_and_both_transports_give_equal_bodies` | *(async)* `(db_session_factory, postgres_schema_database, monkeypatch)` | `@pytest.mark.postgresql`, `@pytest.mark.allow_network` | — |
| `_database` | `(factory)` | — | — |
| `_moments` | `(value, name = '')` | — | — |
| `test_two_equal_reports_at_once_leave_one_record` | *(async)* `(team, monkeypatch)` | `@pytest.mark.parametrize('delivery_store', [pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])], indirect=True)` | — |
| `test_the_work_commands_leave_a_history_without_a_stranger_s_review` | *(async)* `(delivery_store, monkeypatch, github)` | — | Begun, submitted, rejected, submitted again, approved, merged and closed by the agents' own commands. |
