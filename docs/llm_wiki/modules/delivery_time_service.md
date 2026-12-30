# delivery_time_service Module

**Path:** `backend/app/services/delivery_time_service.py`

## Description

Record and read the elapsed delivery time of tasks.

Most moments of a delivery are stored already: attempts, review assignments, approvals,
merges, acceptance and deployments. They are computed when read. What is stored nowhere
else goes into the task event ledger as ``delivery.stages_recorded``: what GitHub catch-up
read about workflow runs, commits and containment, and what an adapter or agent reported.
Neither changes the task, its version, its status or its plan.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `require_project` |
| `app.commands` | `PlanningConflict`, `atomic_command` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.iteration` | `Iteration` |
| `app.models.release` | `Release`, `ReleaseDeployment`, `release_tasks` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.task_postponement` | `TaskPostponement` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS`, `MAX_ITERATION_TREE_TASKS`, `CollectionLimitExceededError` |
| `app.schemas.delivery_time` | `DeliveryStagesReceipt`, `DeliveryStagesWrite`, `DeliveryTimeResponse`, `IterationDeliveryTimeResponse` |
| `app.services` | `delivery_time` |
| `app.services.delivery_evidence` | `delivery_evidence`, `has_delivery_state` |
| `app.services.delivery_time` | `Current`, `Entry`, `Unread`, `parse_time` |
| `app.services.external_link_service` | `current_link_observation` |
| `app.services.task_service` | `TaskService`, `TaskService` |
| `app.utils.github_links` | `commit_url_sha`, `full_commit_sha`, `pull_request_key` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `asyncio` | `asyncio` |
| `collections.abc` | `Iterable`, `Sequence` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `datetime` | `datetime`, `timedelta` |
| `functools` | `cached_property` |
| `json` | `json` |
| `sqlalchemy` | `select`, `update` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/delivery_time_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/delivery_time_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (9) |
| Outbound | `backend` (19) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 28 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Reported](../entities/Reported.md) | 55 | — | Everything stated about one reported key. The order of the statements does not matter. |
| [Recorded](../entities/Recorded.md) | 83 | — | The recorded stage facts of one task. |
| [Verdict](../entities/delivery_time_service_Verdict.md) | 127 | — | — |
| [Facts](../entities/delivery_time_service_Facts.md) | 139 | — | The stored facts of one task that its times are computed from. |
| [TaskTime](../entities/TaskTime.md) | 185 | — | The computed times of one task. |
| [DeliveryTimeService](../entities/DeliveryTimeService.md) | 218 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_party` | `(event, payload) -> dict[str, Any]` | — | — |
| `_key` | `(item) -> tuple` | — | — |
| `_text` | `(value: datetime) -> str` | — | — |
| `_in_turns` | *(async)* `(items)` | — | Yield to other requests between items, so that a large iteration does not hold the server. |
| `_without_read` | `(answer)` | — | — |
| `task_time` | `(facts: Facts) -> TaskTime` | — | The stages, waits and spans of one task from its stored facts. |
| `_preparation` | `(facts: Facts) -> Iterable[Entry]` | — | — |
| `_reported` | `(facts: Facts) -> Iterable[Entry]` | — | — |
| `_merges` | `(facts: Facts) -> list[Entry]` | — | — |
| `_reviews` | `(facts: Facts) -> list[Entry]` | — | Each review from the later of assignment and submission to its verdict, waiting for the reviewer included. |
| `_waits` | `(facts: Facts, merges: Sequence[Entry]) -> tuple[list[Entry], list[str]]` | — | The waits that stored facts bound on both sides, or that still last. |
| `_deployment` | `(facts: Facts, current: Current)` | — | The first accepted deployment that contains the current work, or why none is known. |
