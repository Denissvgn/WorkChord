# test_iteration_dispatch_merge_prerequisites Module

**Path:** `backend/tests/test_iteration_dispatch_merge_prerequisites.py`

## Description

Portable dispatch under an iteration that requires verified prerequisite merges.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentRun`, `AgentTaskAssignment` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.schemas.task_domain` | `TaskActionRequest`, `TaskActionRequest` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.task_domain_service` | `TaskDomainService`, `TaskDomainService` |
| `app.utils` | `time` |
| `asyncio` | `asyncio` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_agent_discovery_report` | `frozen_working_day` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_iteration_dispatch` | `REPO`, `URL`, `approve_stack`, `dispatch_fixture`, `git`, `invoke` |
| `tests.test_schedule_follows_actual_dates` | `_client` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_dispatch_merge_prerequisites.py"]
    n1 --> n0
    click n1 "../modules/test_iteration_dispatch_merge_prerequisites.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Incident](../entities/Incident.md) | 129 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `commit` | `(root, message, *parents)` | — | — |
| `observe_merge` | *(async)* `(db, task_id, number, head, merge, branch = 'trunk')` | — | Record the provider-written merge observation a refresh or webhook would store. |
| `accept_independently` | *(async)* `(db, task_id)` | — | — |
| `merged_predecessor` | *(async)* `(db, scenario, dependent_id, head, merge)` | — | An accepted predecessor whose authenticated submission merged into the target. |
| `strict_policy` | *(async)* `(factory, scenario, *, enabled = True, branch = 'trunk')` | — | — |
| `consumer_runs` | *(async)* `(factory, task_id)` | — | — |
| `lane` | `(journal, actor_id)` | — | — |
| `incident` | *(async)* `(dispatch_fixture)` | `@pytest.fixture` | A free worker, a pre-merge stack approval, an open predecessor PR and another merged predecessor. |
| `ready` | *(async)* `(incident)` | — | — |
| `test_incident_replay_holds_until_verified_merges_then_starts_once` | *(async)* `(incident, capsys)` | — | — |
| `test_changed_prerequisite_withdraws_reservation` | *(async)* `(incident, capsys, change)` | `@pytest.mark.parametrize('change', ['rework', 'changed_head', 'missing_merge'])` | — |
| `change_prerequisite` | *(async)* `(incident, change)` | — | Apply one change to the merged predecessor and return the hold dispatch should report. |
| `test_changed_prerequisite_after_lost_begin_response_routes_run_to_worker` | *(async)* `(incident, monkeypatch, capsys, change)` | `@pytest.mark.parametrize('change', ['missing_merge', 'rework', 'changed_head'])` | — |
| `test_resumed_run_rechecks_recorded_merges_and_live_target` | *(async)* `(incident, capsys, change)` | `@pytest.mark.parametrize('change', ['different_merge', 'rewritten_base'])` | — |
| `test_non_boolean_profile_requirement_fails_loudly` | *(async)* `(incident, capsys, value)` | `@pytest.mark.parametrize('value', ['"true"', '1'])` | — |
| `test_prerequisite_change_during_begin_withholds_launch` | *(async)* `(incident, monkeypatch, capsys)` | — | — |
