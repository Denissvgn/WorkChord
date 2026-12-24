# live_attempt Module

**Path:** `backend/app/services/live_attempt.py`

## Description

Keep a begun attempt valid across recorded updates of its linked pull requests.

Every pull request observation that WorkChord records reserves its own task
version, although it leaves what the worker must do unchanged. An accepted
execution assignment stays current across such versions only when the server's
own records prove that nothing else happened. Queued work, reviews and every
other version keep the exact comparison in ``execution_planning_window``.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentIdempotencyRecord`, `TaskEvent` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError` |
| `app.services.agent_service` | `AgentConflictError` |
| `app.services.execution_planning_window` | `assignment_matches`, `require_window_authority`, `window_authority_matches` |
| `app.services.external_link_service` | `current_link_observation`, `ExternalLinkService` |
| `app.services.task_service` | `TaskService` |
| `app.utils.github_links` | `GitHubLinkError`, `parse_github_url`, `pull_request_key` |
| `contextlib` | `aclosing` |
| `json` | `json` |
| `sqlalchemy` | `select`, `inspect` |
| `typing` | `Any`, `NamedTuple`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/live_attempt.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/live_attempt.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_ContextChange](../entities/ContextChange.md) | 42 | `NamedTuple` | — |
| [_LinkedPull](../entities/LinkedPull.md) | 185 | `NamedTuple` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_link_ids` | `(values: Any) -> frozenset[int]` | — | The distinct link IDs of a list, or none when any entry is not one. |
| `_context_change` | `(payload: str) -> Optional[_ContextChange]` | — | Read one recorded context change; None when it does not say which version it reserved. |
| `_context_changes` | *(async)* `(db, task_id: int, limit: int) -> list[Optional[_ContextChange]]` | — | The task's newest context changes. Only the server writes these events as the system. |
| `_receipt_task` | *(async)* `(db, assignment, *operations: str) -> Optional[dict]` | — | The task as the server's newest receipt of these commands returned it to the worker. |
| `_same_scope` | *(async)* `(db, task, received: dict) -> bool` | — | — |
| `only_observed_updates` | *(async)* `(db, task, assignment) -> bool` | — | Whether recorded updates of already linked pull requests are all that happened to a begun attempt. |
| `live_attempt_matches` | *(async)* `(db, task, assignment, *, lock = False) -> bool` | — | Whether an assignment is current for its task, for reads that report on live work. |
| `live_task_versions` | *(async)* `(db, task, assignment) -> range` | — | The expected task versions a worker command may name for its locked, live attempt. |
| `submitted_commit` | `(data) -> Optional[str]` | — | The one head commit a submission names, read the same way as for its review candidate. |
| `_linked_pulls` | `(rows, updated: set[int]) -> dict[str, _LinkedPull]` | — | — |
| `_delivers_current_head` | `(data, commit: Optional[str], pulls: dict[str, _LinkedPull]) -> bool` | — | Whether a submission delivers the current head, after an update of a linked pull request. |
| `require_observed_head` | *(async)* `(db, task, assignment, data) -> None` | — | After an update recorded since begin, refuse a submission that does not deliver the current head. |
