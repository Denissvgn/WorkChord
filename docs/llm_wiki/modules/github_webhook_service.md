# github_webhook_service Module

**Path:** `backend/app/services/github_webhook_service.py`

## Description

GitHub webhook intake service.

For a matched merge with a delivery ID, the service records a delivery receipt listing the matched links separately from their task timeline entries. Redelivery skips links already recorded for that delivery. A legacy receipt naming one link still allows the merge to reach other matching links that have yet to record it.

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
| `app.services.github_reconciliation_service` | `observed_head_keeps_acceptance` |
| `app.services.github_status_automation_service` | `GitHubStatusAutomationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.language_service` | `LanguageCode`, `localized`, `resolve_runtime_ui_language` |
| `app.services.outbound_webhook_service` | `emit_outbound_webhook_event` |
| `app.services.system_settings_service` | `RuntimeSettingsService` |
| `app.services.task_context_revision_service` | `lock_task_context`, `reserve_task_context_revision` |
| `app.services.task_service` | `TaskService` |
| `app.services.triage_service` | `TriageService` |
| `app.utils.github_links` | `pull_request_key` |
| `datetime` | `datetime`, `timezone` |
| `hashlib` | `hashlib` |
| `hmac` | `hmac` |
| `json` | `json` |
| `sqlalchemy` | `func`, `or_`, `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any`, `Optional` |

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
| Inbound | `backend` (3) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [GitHubWebhookConfigurationError](../entities/GitHubWebhookConfigurationError.md) | 41 | `RuntimeError` | Raised when webhook processing is not configured. |
| [GitHubWebhookSignatureError](../entities/GitHubWebhookSignatureError.md) | 45 | `ValueError` | Raised when a webhook signature is missing or invalid. |
| [GitHubWebhookPayloadError](../entities/GitHubWebhookPayloadError.md) | 49 | `ValueError` | Raised when a webhook payload cannot be processed. |
| [GitHubWebhookService](../entities/GitHubWebhookService.md) | 53 | — | Verify and process GitHub webhook deliveries. |
