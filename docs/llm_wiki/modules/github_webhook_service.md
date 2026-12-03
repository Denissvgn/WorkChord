# github_webhook_service Module

**Path:** `backend/app/services/github_webhook_service.py`

## Description

GitHub webhook intake service.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `atomic_command`, `commit_or_flush`, `lock_planning` |
| `app.config` | `get_settings` |
| `app.models.agent` | `TaskEvent` |
| `app.models.external_link` | `ExternalLink`, `ExternalLinkEntityType` |
| `app.models.triage` | `TriageItem` |
| `app.schemas.github` | `GitHubStatusAutomationResult`, `GitHubWebhookResponse` |
| `app.schemas.triage` | `TriageItemCreate` |
| `app.services.external_link_service` | `ExternalLinkService`, `current_link_observation` |
| `app.services.github_reconciliation_service` | `observations_keep_acceptance` |
| `app.services.github_status_automation_service` | `GitHubStatusAutomationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.language_service` | `LanguageCode`, `localized`, `resolve_runtime_ui_language` |
| `app.services.outbound_webhook_service` | `emit_outbound_webhook_event` |
| `app.services.project_github_repository_service` | `ProjectGitHubRepositoryService` |
| `app.services.release_service` | `ReleaseRefusal`, `ReleaseService` |
| `app.services.system_settings_service` | `RuntimeSettingsService` |
| `app.services.task_context_revision_service` | `lock_task_context`, `reserve_task_context_revision` |
| `app.services.task_service` | `TaskService` |
| `app.services.triage_service` | `TriageService` |
| `app.utils.github_links` | `GitHubLinkError`, `parse_github_url`, `pull_request_key` |
| `contextlib` | `aclosing` |
| `datetime` | `datetime`, `timezone` |
| `hashlib` | `hashlib` |
| `hmac` | `hmac` |
| `json` | `json` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any`, `Optional` |
| `urllib.parse` | `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/github_webhook_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/github_webhook_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitHubWebhookConfigurationError](../entities/GitHubWebhookConfigurationError.md) | 46 | `RuntimeError` | Raised when webhook processing is not configured. |
| [GitHubWebhookSignatureError](../entities/GitHubWebhookSignatureError.md) | 50 | `ValueError` | Raised when a webhook signature is missing or invalid. |
| [GitHubWebhookPayloadError](../entities/GitHubWebhookPayloadError.md) | 54 | `ValueError` | Raised when a webhook payload cannot be processed. |
| [GitHubWebhookService](../entities/GitHubWebhookService.md) | 58 | — | Verify and process GitHub webhook deliveries. |
