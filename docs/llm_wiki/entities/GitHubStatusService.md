# GitHubStatusService

**Location:** `backend/app/services/github_status_service.py:182`
**Kind:** Class
**Bases:** —
**Module:** [github_status_service](../modules/github_status_service.md)

## Description

Refresh cached GitHub pull request metadata for external links.

Every request to GitHub leaves through ``_fetch_resource``, which first asks
``require_reads``. A new caller needs no check of its own.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession, settings_override = None, transport: Optional[httpx.AsyncBaseTransport] = None)` | — | — |
| `from_runtime` | *(async)* `(db: AsyncSession, transport: Optional[httpx.AsyncBaseTransport] = None) -> 'GitHubStatusService'` | `@classmethod` | Construct the service from DB-backed runtime GitHub settings. |
| `require_reads` | `() -> None` | — | Refuse unless this server has a token or may read without one; a demo is refused whatever is set. |
| `_now_iso` | `() -> str` | — | Return an API-friendly UTC timestamp. |
| `_headers` | `() -> dict[str, str]` | — | Build GitHub request headers. |
| `_pr_metadata` | `(link: ExternalLink) -> tuple[str, str, int]` | — | Extract GitHub PR identity from the linked URL. |
| `status_from_payload` | `(payload: dict[str, Any]) -> str` | — | Normalize GitHub PR state into the external link status field. |
| `observation_from_payload` | `(payload: dict[str, Any]) -> dict[str, Any]` | `@staticmethod` | The head, target and closure facts a pull request payload states. |
| `is_stale_observation` | `(metadata: dict[str, Any], payload: dict[str, Any]) -> bool` | `@staticmethod` | Whether a payload is older than what the link already records. |
| `matches_pull_request` | `(payload: dict[str, Any], repository: str, number: int) -> bool` | `@staticmethod` | Reject provider identity fields that contradict the requested pull request. |
| `record_merge_observation` | `(link: ExternalLink, status: str, observation: dict[str, Any]) -> None` | — | Record a provider-confirmed merge for this PR identity. |
| `_apply_refreshed_merge_rule` | *(async)* `(link: ExternalLink) -> None` | — | — |
| `checks_from_runs` | `(runs_payload: Any) -> dict[str, Any]` | `@staticmethod` | Summarize the check runs GitHub reports for one commit. |
| `observe_checks` | *(async)* `(owner: str, repo: str, head_sha: Any) -> dict[str, Any]` | — | Read the checks of the observed head; a read failure is recorded, not raised. |
| `observed_closure_key` | *(async)* `(link: ExternalLink, status: str, observation: dict[str, Any]) -> str` | — | The identity of one merge or unmerged closure of a linked pull request. |
| `lock_link_after_task` | *(async)* `(link_id: int) -> Optional[ExternalLink]` | — | Re-read a link under a row lock, discarding any cached copy. |
| `_record_observed_closure` | *(async)* `(link: ExternalLink, status: str, observation: dict[str, Any]) -> None` | — | Record a merge or unmerged closure seen by catch-up as a GitHub task event, once. |
| `_fetch_pull_request` | *(async)* `(owner: str, repo: str, number: int) -> dict[str, Any]` | — | Fetch one pull request payload from GitHub. |
| `_fetch_pr_resource` | *(async)* `(owner, repo, number, suffix = '')` | — | — |
| `_fetch_resource` | *(async)* `(url)` | — | — |
| `_check_review_commits` | `(commits, count, expected_sha, attributed_commits, failure_context = None)` | `@staticmethod` | — |
| `verify_review_range` | *(async)* `(base, head, attributed_commits, *, failure_context = None)` | — | Verify every commit after the submitted immutable base. |
| `verify_review_head` | *(async)* `(pr, expected_sha, attributed_commits, *, expected_repository = None, failure_context = None)` | — | Observe the exact PR candidate and flag additional, unbound authors. |
| `_provider_error_message` | `(error: Exception) -> str` | — | Convert provider exceptions into a safe cached message. |
| `fetch_pull_request` | *(async)* `(link_id: int) -> Optional[FetchedPullRequest]` | — | Read one linked pull request from GitHub while holding no lock. |
| `refresh_pull_request_status` | *(async)* `(link_id: int) -> Optional[ExternalLink]` | — | Refresh a GitHub PR link and cache status metadata. |
| `apply_fetched_pull_request` | *(async)* `(fetched: FetchedPullRequest) -> Optional[ExternalLink]` | — | Apply a single completed fetch under the same locks used for task catch-up. |
| `record_fetched_pull_requests` | *(async)* `(task_id: int, fetched: list[FetchedPullRequest], *, further: Optional[dict[str, Any]] = None) -> None` | — | Apply a catch-up atomically under one task revision, with what it read further for the elapsed times. |
| `_record_fetched` | *(async)* `(task_id: Optional[int], fetched: list[FetchedPullRequest], *, batch: bool, further: Optional[dict[str, Any]] = None) -> list[ExternalLink]` | — | — |
| `_apply_locked` | *(async)* `(link: ExternalLink, fetched: FetchedPullRequest) -> bool` | — | Apply the result to its locked row and report a fresh merge observation. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubStatusService (backend/app/services/github_status_service.py)"]
    n1["backend/app/cli/iteration_review.py"]
    n2["get_github_status_service (backend/app/routers/tasks.py)"]
    n3["refresh_github_external_link (backend/app/routers/tasks.py)"]
    n4["FurtherReads.__init__ (backend/app/services/delivery_time_github.py)"]
    n5["read_further (backend/app/services/delivery_time_github.py)"]
    n6["backend/app/services/github_reconciliation_service.py"]
    n7["GitHubStatusService.from_runtime (backend/app/services/github_status_service.py)"]
    n8["GitHubWebhookService.__init__ (backend/app/services/github_webhook_service.py)"]
    n9["backend/app/services/manual_provenance_service.py"]
    n10["backend/app/services/review_provenance.py"]
    n11["_catch_up (backend/tests/database/test_github_closure_concurrency.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/github_status_service.md"
    click n1 "../modules/iteration_review.md"
    click n2 "../modules/tasks.md"
    click n3 "../modules/tasks.md"
    click n4 "../modules/delivery_time_github.md"
    click n5 "../modules/delivery_time_github.md"
    click n6 "../modules/github_reconciliation_service.md"
    click n7 "../modules/github_status_service.md"
    click n8 "../modules/github_webhook_service.md"
    click n9 "../modules/manual_provenance_service.md"
    click n10 "../modules/review_provenance.md"
    click n11 "../modules/test_github_closure_concurrency.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [github_status_service](../modules/github_status_service.md) | 30 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_review` | import | [iteration_review](../modules/iteration_review.md) | — |
| `get_github_status_service` | type_reference | [tasks](../modules/tasks.md) | — |
| `refresh_github_external_link` | type_reference | [tasks](../modules/tasks.md) | — |
| `FurtherReads.__init__` | type_reference | [delivery_time_github](../modules/delivery_time_github.md) | — |
| `read_further` | type_reference | [delivery_time_github](../modules/delivery_time_github.md) | — |
| `github_reconciliation_service` | import | [github_reconciliation_service](../modules/github_reconciliation_service.md) | — |
| `GitHubStatusService.from_runtime` | call | [github_status_service](../modules/github_status_service.md) | 1 |
| `GitHubStatusService.from_runtime` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `GitHubWebhookService.__init__` | call | [github_webhook_service](../modules/github_webhook_service.md) | 1 |
| `manual_provenance_service` | import | [manual_provenance_service](../modules/manual_provenance_service.md) | — |
| `review_provenance` | import | [review_provenance](../modules/review_provenance.md) | — |
| `_catch_up` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |

> References: showing 12 of 31 logical references; 19 omitted by the 12-row generated summary limit.
