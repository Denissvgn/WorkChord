# delivery_time_github Module

**Path:** `backend/app/services/delivery_time_github.py`

## Description

What GitHub catch-up reads further for elapsed delivery times.

The reads go through the same gate as every other GitHub request, and only when the
server has a token. They run before any lock is taken. A bound on their number and on
their time keeps one catch-up short; what is left unread is named, and the next catch-up
goes on from what is stored.

Every value is checked before it is used or stored. What cannot be used fails its own item
only, is named and is asked again; it never stops the catch-up.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `redact_text` |
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentRun` |
| `app.query_limits` | `CollectionLimitExceededError` |
| `app.services.delivery_time` | `parse_time` |
| `app.services.delivery_time_service` | `DeliveryTimeService`, `Recorded` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_status_service` | `FetchedPullRequest`, `GitHubStatusService`, `provider_error_code` |
| `app.utils.github_links` | `full_commit_sha`, `pull_request_key` |
| `collections.abc` | `Awaitable`, `Callable` |
| `httpx` | `httpx` |
| `logging` | `logging` |
| `re` | `re` |
| `sqlalchemy` | `select` |
| `time` | `time` |
| `typing` | `Any`, `Optional` |
| `urllib.parse` | `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/delivery_time_github.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/delivery_time_github.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (4) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Unread](../entities/delivery_time_github_Unread.md) | 50 | `Exception` | This could not be read; its text is the code that says why. |
| [FurtherReads](../entities/FurtherReads.md) | 110 | — | The bounded further requests of one catch-up. |
| [_PullReads](../entities/PullReads.md) | 230 | — | The further reads of one pull request, most useful first. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_object` | `(value: Any) -> dict[str, Any]` | — | — |
| `_number` | `(value: Any) -> int` | — | — |
| `_text` | `(value: Any) -> str` | — | A text that both databases can store: no lone surrogate, and no NUL, which PostgreSQL's JSON cannot read back. |
| `_list` | `(value: Any) -> list[Any]` | — | — |
| `_time` | `(value: Any) -> str` | — | — |
| `_commit` | `(value: Any) -> str` | — | — |
| `_optional` | `(check: Callable[[Any], Any], value: Any) -> Any` | — | For what GitHub documents as null or absent. |
| `_own_failure` | `(error: Exception) -> bool` | — | Whether the failure says something about this item only, so that the next one is worth a request. |
| `read_further` | *(async)* `(db, github: GitHubStatusService, task_id: int, fetched: list[FetchedPullRequest], *, began: float) -> Optional[dict[str, Any]]` | — | Read runs, first commits and containment for a task's pull requests, holding no lock. |
| `_tasks_per_pull` | *(async)* `(db, known: Recorded, fetched: list[FetchedPullRequest]) -> dict[str, int]` | — | How many tasks link each pull request whose commits are read, tasks hidden from the caller included. |
