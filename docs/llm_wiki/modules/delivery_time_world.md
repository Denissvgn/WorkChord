# delivery_time_world Module

**Path:** `backend/tests/support/delivery_time_world.py`

## Description

Deliveries with fixed times, and a GitHub that answers about their workflow runs.

Facts are written with the time they happened, so a test reads exact seconds. ``FakeActions``
filters and pages its answers as GitHub does; nothing here reaches the network.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.calendar` | `Calendar` |
| `app.models.identity` | `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release`, `ReleaseDeployment` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.schemas.delivery_time` | `DeliveryStagesWrite` |
| `app.services` | `delivery_time_github` |
| `app.services.delivery_time_service` | `STAGES_RECORDED`, `DeliveryTimeService` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `datetime` | `UTC`, `date`, `datetime`, `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `sqlalchemy` | `select` |
| `tests.support.transactions` | `reload_session_fixture` |
| `urllib.parse` | `parse_qs` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/support/delivery_time_world.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/delivery_time_world.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [World](../entities/delivery_time_world_World.md) | 64 | — | One project with one iteration, its deliveries, and a person who accepts them. |
| [FakeActions](../entities/FakeActions.md) | 259 | — | A repository on GitHub: pull requests, commits, workflow runs, jobs and comparisons. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `at` | `(clock, day = DAY)` | — | 10:30 or 10:30:01 on the fixed day; a datetime stays as it is. |
| `z` | `(clock)` | — | — |
| `local` | `(external_id, start = None, end = None, *, stage = 'local_qualification', revision = R1, **values)` | — | One reported entry; a wait has no revision. |
| `hold` | `(external_id, start = None, end = None, reason = 'publication_hold', **values)` | — | — |
| `stage` | `(read, name)` | — | — |
| `seconds` | `(read, name)` | — | — |
| `parts` | `(span)` | — | — |
| `codes` | `(read, name)` | — | — |
| `waits` | `(read, reason)` | — | — |
| `job` | `(number, start, end, *, name = 'Backend', conclusion = 'success', created = None, attempt = 1, status = 'completed', runner = 7, steps = 2)` | — | A job as GitHub lists it. ``runner`` 0 or None with ``steps`` 0 is one that no runner took. |
| `real_shapes` | `(prefix)` | — | One job of each shape that GitHub was seen to give a completed job, with ids after ``prefix``. |
| `is_real` | `(item)` | — | Whether GitHub was seen to give a completed job this shape: a runner always has steps and an end after its start. |
| `_json` | `(body)` | — | An answer as GitHub writes it: other characters escaped, so a lone surrogate can be sent. |
| `rate_limited` | `()` | — | — |
| `broken` | `(status = 500)` | — | — |
| `moment` | `(text)` | — | — |
| `recorded_delivery` | *(async)* `(world, github)` | — | A real delivery: saved, held for three days, then checked, merged, accepted and deployed within hours. |
| `ranked_waits` | *(async)* `(world, github)` | — | An iteration with four waits for a merge, one of them while checks ran, one for a worker and one that still lasts. |
