# FetchedPullRequest

**Location:** `backend/app/services/github_status_service.py:35`
**Kind:** Class
**Bases:** —
**Module:** [github_status_service](../modules/github_status_service.md)

**Decorators:** `@dataclass`

## Description

One pull request link as read from GitHub, before anything is locked or saved.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `link_id` | `int` | *required* | — |
| `entity_type` | `str` | *required* | — |
| `entity_id` | `int` | *required* | — |
| `owner` | `str` | *required* | — |
| `repo` | `str` | *required* | — |
| `number` | `int` | *required* | — |
| `refreshed_at` | `str` | *required* | — |
| `payload` | `Optional[dict[str, Any]]` | `None` | — |
| `observation` | `Optional[dict[str, Any]]` | `None` | — |
| `checks` | `Optional[dict[str, Any]]` | `None` | — |
| `error` | `Optional[Exception]` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `matches_link` | `(link: ExternalLink) -> bool` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FetchedPullRequest (backend/app/services/github_status_service.py)"]
    n1["GitHubStatusService._apply_locked (backend/app/services/github_status_service.py)"]
    n2["GitHubStatusService._record_fetched (backend/app/services/github_status_service.py)"]
    n3["GitHubStatusService.apply_fetched_pull_request (backend/app/services/github_status_service.py)"]
    n4["GitHubStatusService.fetch_pull_request (backend/app/services/github_status_service.py)"]
    n5["GitHubStatusService.record_fetched_pull_requests (backend/app/services/github_status_service.py)"]
    n6["observed (backend/tests/test_live_attempt_updates.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/github_status_service.md"
    click n1 "../modules/github_status_service.md"
    click n2 "../modules/github_status_service.md"
    click n3 "../modules/github_status_service.md"
    click n4 "../modules/github_status_service.md"
    click n5 "../modules/github_status_service.md"
    click n6 "../modules/test_live_attempt_updates.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [github_status_service](../modules/github_status_service.md) | 1 | `checks`, `entity_id`, `entity_type`, `error`, `link_id`, `number`, `observation`, `owner`, `payload`, `refreshed_at`, `repo` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `GitHubStatusService._apply_locked` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `GitHubStatusService._record_fetched` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `GitHubStatusService.apply_fetched_pull_request` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `GitHubStatusService.fetch_pull_request` | call | [github_status_service](../modules/github_status_service.md) | 1 |
| `GitHubStatusService.fetch_pull_request` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `GitHubStatusService.record_fetched_pull_requests` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `observed` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
