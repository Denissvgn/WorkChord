# test_iteration_advisory_server Module

**Path:** `backend/tests/test_iteration_advisory_server.py`

## Description

The advisory commands on WorkChord's own routes, and the formal review that follows them.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_advisory`, `iteration_publish` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_supervisor` | `_independent_review` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.task` | `Task` |
| `app.schemas.task` | `TaskCreate` |
| `app.schemas.task_brief` | `BriefCriterion`, `TaskBrief` |
| `app.services` | `agent_service`, `agent_work_service`, `work_metrics` |
| `app.services.task_service` | `TaskService` |
| `app.utils` | `time` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `functools` | `partial` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `tests.support.advisory` | `ADMIN`, `Delivery`, `finding`, `longest_observed`, `words` |
| `tests.test_agent_discovery_report` | `NOW`, `frozen_working_day` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_iteration_review` | `HEAD`, `command_headers`, `delivery`, `submitted_delivery` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_advisory_server.py"]
    n1 --> n0
    click n1 "../modules/test_iteration_advisory_server.md"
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
| `live` | *(async)* `(delivery_store, frozen_working_day, monkeypatch, tmp_path, deployed_agent_skill_release)` | `@pytest.fixture` | A worker with a live claim, a frozen candidate, and every request answered by the application. |
| `_command` | `(candidate, monkeypatch, arguments, key)` | — | — |
| `test_an_advisory_is_noted_and_moves_nothing` | *(async)* `(live)` | — | — |
| `test_a_lost_reply_and_an_ended_lease_leave_one_event_each` | *(async)* `(live, capsys)` | — | — |
| `test_whatever_is_accepted_fits_the_event` | *(async)* `(live, capsys)` | — | — |
| `test_a_brief_with_a_credential_is_not_asked_about` | *(async)* `(live, capsys)` | — | — |
| `test_a_delivery_does_not_wait_for_an_advisory` | *(async)* `(live, capsys)` | — | — |
| `clear_journal` | `(path, head)` | — | — |
| `test_the_formal_review_still_covers_every_criterion_at_the_published_head` | *(async)* `(delivery, tmp_path, advised, capsys)` | `@pytest.mark.parametrize('advised', [HEAD, '9' * 40])` | — |
| `test_the_files_of_an_advisory_are_no_review_and_no_submission` | *(async)* `(delivery, tmp_path, capsys)` | — | — |
