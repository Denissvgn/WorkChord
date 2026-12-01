# test_github_closure_concurrency Module

**Path:** `backend/tests/database/test_github_closure_concurrency.py`

## Description

Concurrent webhook and catch-up observations record each closure and resolution once.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.config` | `get_settings` |
| `app.database_config` | `parse_database_configuration` |
| `app.models.agent` | `TaskEvent` |
| `app.models.calendar` | `Calendar` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.routers.tasks` | `refresh_github_external_link`, `update_external_link` |
| `app.schemas.external_link` | `ExternalLinkUpdate`, `TaskExternalLinkCreate` |
| `app.schemas.github` | `GitHubStatusAutomationRuleCreate` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.github_status_automation_service` | `GitHubStatusAutomationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.upgrade_service` | `bootstrap_database_schema` |
| `asyncio` | `asyncio` |
| `datetime` | `date` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncEngine`, `AsyncSession`, `async_sessionmaker`, `create_async_engine` |
| `tests.support` | `AsyncBarrier` |
| `tests.test_github_reconciliation` | `FakeGitHub`, `_deliver_webhook`, `_delivery_payload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/database/test_github_closure_concurrency.py"]
    n1 --> n0
    click n1 "../modules/test_github_closure_concurrency.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `factory` | *(async)* `(request, configure_database, db_session_factory) -> async_sessionmaker[AsyncSession]` | `@pytest_asyncio.fixture(params=[pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network])])` | — |
| `_pull` | `(number: int, *, merged: bool) -> dict` | — | — |
| `_session` | `(factory, project_id: int) -> AsyncSession` | — | — |
| `_seed` | *(async)* `(factory, number: int, *, target_branch: str \| None = 'main') -> tuple[int, int, int]` | — | An open pull request linked to a task, as the last observation left it. |
| `_transport` | `(pull: dict, barrier: AsyncBarrier) -> httpx.MockTransport` | — | — |
| `_catch_up` | *(async)* `(factory, project_id: int, link_id: int, pull: dict, barrier: AsyncBarrier) -> None` | — | — |
| `_webhook` | *(async)* `(factory, pull: dict, barrier: AsyncBarrier, delivery_id: str)` | — | — |
| `_closure_events` | *(async)* `(factory, task_id: int) -> list[str]` | — | — |
| `_assert_resolution` | *(async)* `(factory, task_id: int, merged: bool) -> None` | — | — |
| `test_retargeted_pull_uses_its_own_observations` | *(async)* `(factory, monkeypatch, replacement_time, source, historical)` | `@pytest.mark.parametrize(('replacement_time', 'source', 'historical'), [pytest.param('11:00', 'webhook', False, id='earlier-webhook'), pytest.param('11:00', 'refresh', False, id='earlier-refresh'), pytest.param('11:00', 'catch-up', False, id='earlier-catch-up'), pytest.param('12:00', 'webhook', False, id='equal-webhook'), pytest.param('13:00', 'webhook', False, id='later-webhook'), pytest.param('11:00', 'webhook', True, id='historical-webhook'), pytest.param('11:00', 'catch-up', True, id='historical-catch-up')])` | — |
| `test_two_racing_catch_ups_record_the_closure_once` | *(async)* `(factory, merged) -> None` | `@pytest.mark.parametrize('merged', [True, False], ids=['merge', 'unmerged-closure'])` | — |
| `test_a_catch_up_racing_the_closure_webhook_records_the_closure_once` | *(async)* `(factory, merged) -> None` | `@pytest.mark.parametrize('merged', [True, False], ids=['merge', 'unmerged-closure'])` | — |
| `test_batch_catch_up_racing_second_link_webhook_resolves_once` | *(async)* `(factory, monkeypatch) -> None` | — | — |
| `_shared_pull` | *(async)* `(factory, branches = ('main', 'main'))` | — | — |
| `_assert_shared_merge` | *(async)* `(factory, tasks, resolutions)` | — | — |
| `test_shared_pull_merge_evaluates_each_tasks_own_project` | *(async)* `(factory, branches, extra_pull, resolutions)` | `@pytest.mark.parametrize(('branches', 'extra_pull', 'resolutions'), [pytest.param((None, 'main'), False, (False, True), id='eligible-second'), pytest.param(('main', 'main'), False, (True, True), id='both-eligible'), pytest.param(('release', 'main'), False, (False, True), id='different-targets'), pytest.param(('main', 'main'), True, (False, True), id='other-open-pull')])` | — |
| `test_shared_pull_merge_redelivery_skips_all_recorded_links` | *(async)* `(factory)` | — | — |
| `test_shared_pull_merge_retry_recovers_link_missing_from_legacy_receipt` | *(async)* `(factory)` | — | — |
| `test_shared_pull_merge_rolls_back_all_links_and_can_retry` | *(async)* `(factory, monkeypatch)` | — | — |
| `test_shared_pull_merge_races_catch_up_and_duplicate_delivery` | *(async)* `(factory)` | — | — |
