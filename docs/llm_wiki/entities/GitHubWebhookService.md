# GitHubWebhookService

**Location:** `backend/app/services/github_webhook_service.py:58`
**Kind:** Class
**Bases:** —
**Module:** [github_webhook_service](../modules/github_webhook_service.md)

## Description

Verify and process GitHub webhook deliveries.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession, settings_override = None)` | — | — |
| `from_runtime` | *(async)* `(db: AsyncSession) -> 'GitHubWebhookService'` | `@classmethod` | Construct the service from DB-backed runtime GitHub settings. |
| `verify_signature` | `(body: bytes, signature_header: Optional[str]) -> None` | — | Verify the GitHub HMAC SHA-256 signature. |
| `parse_payload` | `(body: bytes) -> dict[str, Any]` | — | Parse a JSON webhook body. |
| `_now_iso` | `() -> str` | — | — |
| `_repository_full_name` | `(payload: dict[str, Any]) -> str` | — | — |
| `_pull_request` | `(payload: dict[str, Any]) -> dict[str, Any]` | — | — |
| `_pull_request_number` | `(pr: dict[str, Any]) -> int` | — | — |
| `_external_key` | `(repo_full_name: str, number: int) -> str` | — | — |
| `_sender_login` | `(payload: dict[str, Any]) -> Optional[str]` | — | — |
| `_pull_request_url` | `(pr: dict[str, Any], repo_full_name: str, number: int) -> str` | — | — |
| `_event_type` | `(action: str, status: str) -> str` | — | — |
| `_matching_links` | *(async)* `(repo_full_name: str, number: int, *, merged: bool) -> list[ExternalLink]` | — | — |
| `_event_exists` | *(async)* `(delivery_id: Optional[str]) -> bool` | — | — |
| `_event_payload` | `(*, action: str, delivery_id: Optional[str], repo_full_name: str, number: int, url: str, title: str, status: str, sender: Optional[str], link_id: int, pr: dict[str, Any], ui_language: LanguageCode) -> dict[str, Any]` | — | — |
| `_reserve_observation` | *(async)* `(link: ExternalLink, *, action: str, delivery_id: Optional[str], payload: dict[str, Any]) -> None` | — | Reserve a new task revision for the locked observation. |
| `_update_link_from_pr` | *(async)* `(link: ExternalLink, *, action: str, status: str, delivery_id: Optional[str], repo_full_name: str, pr: dict[str, Any], sender: Optional[str], observation: dict[str, Any]) -> None` | — | — |
| `_existing_triage_item` | *(async)* `(external_key: str) -> Optional[TriageItem]` | — | — |
| `_create_or_get_triage_item` | *(async)* `(*, external_key: str, repo_full_name: str, number: int, title: str, url: str, action: str, status: str, sender: Optional[str]) -> TriageItem` | — | — |
| `_published_release` | `(payload: dict[str, Any]) -> dict[str, Any]` | — | — |
| `_published_at` | `(release: dict[str, Any]) -> datetime` | — | — |
| `_release_link` | `(release: dict[str, Any], repo_full_name: str, tag: str) -> str` | — | The release page GitHub reports, or the canonical tag URL when it reports none we can read. |
| `_eligible_release_for_tag` | *(async)* `(project_id: int, tag: str)` | — | The one eligible release whose version is the tag, or the tag without a leading v. |
| `_report_unmatched_release` | *(async)* `(*, repo_full_name: str, tag: str, url: str, reason: str) -> Optional[int]` | — | Raise a triage item for a published release that cannot ship a WorkChord release, when enabled. |
| `_process_release` | *(async)* `(event: str, delivery_id: Optional[str], payload: dict[str, Any]) -> GitHubWebhookResponse` | — | Ship the WorkChord release a published GitHub release stands for. |
| `process` | *(async)* `(event: str, delivery_id: Optional[str], payload: dict[str, Any]) -> GitHubWebhookResponse` | `@atomic_command` | Process one verified GitHub webhook payload. |
| `_observe_link` | *(async)* `(link: ExternalLink, *, action: str, status: str, delivery_id: Optional[str], repo_full_name: str, number: int, url: str, title: str, sender: Optional[str], pr: dict[str, Any], ui_language: LanguageCode) -> bool` | — | Record a locked link and report whether the delivery was stale. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubWebhookService (backend/app/services/github_webhook_service.py)"]
    n1["get_github_webhook_service (backend/app/routers/github.py)"]
    n2["receive_github_webhook (backend/app/routers/github.py)"]
    n3["GitHubWebhookService.from_runtime (backend/app/services/github_webhook_service.py)"]
    n4["_deliver_webhook (backend/tests/test_github_reconciliation.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/github_webhook_service.md"
    click n1 "../modules/routers_github.md"
    click n2 "../modules/routers_github.md"
    click n3 "../modules/github_webhook_service.md"
    click n4 "../modules/test_github_reconciliation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [github_webhook_service](../modules/github_webhook_service.md) | 27 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_github_webhook_service` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `receive_github_webhook` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `GitHubWebhookService.from_runtime` | call | [github_webhook_service](../modules/github_webhook_service.md) | 1 |
| `GitHubWebhookService.from_runtime` | type_reference | [github_webhook_service](../modules/github_webhook_service.md) | — |
| `_deliver_webhook` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |
