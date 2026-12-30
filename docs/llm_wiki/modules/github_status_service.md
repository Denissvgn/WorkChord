# github_status_service Module

**Path:** `backend/app/services/github_status_service.py`

## Description

GitHub pull request status refresh service.

Candidate verification reads a pull request’s current head or compares an immutable base and head in the submitted repository. Every commit in the bounded range must have attributable evidence. Incomplete pagination, an unexpected head or unattributed contributors prevent a passing candidate observation.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `require_project` |
| `app.commands` | `PlanningConflict`, `command_transaction` |
| `app.config` | `get_settings` |
| `app.models.agent` | `TaskEvent` |
| `app.models.external_link` | `ExternalLink`, `ExternalLinkEntityType` |
| `app.models.task` | `Task` |
| `app.refusal_next_steps` | `next_step_for` |
| `app.schemas.system_settings` | `GitHubReads` |
| `app.services.delivery_time_service` | `DeliveryTimeService` |
| `app.services.external_link_service` | `ExternalLinkService`, `ExternalLinkValidationError`, `current_link_observation` |
| `app.services.github_reconciliation_service` | `observations_keep_acceptance` |
| `app.services.github_status_automation_service` | `GitHubStatusAutomationService` |
| `app.services.system_settings_service` | `RuntimeSettingsService`, `github_reads_state` |
| `app.services.task_context_revision_service` | `lock_task_context`, `reserve_task_context_revision` |
| `app.services.task_service` | `TaskService` |
| `app.utils.github_links` | `pull_request_key` |
| `app.utils.url_policy` | `normalize_provider_api_url` |
| `dataclasses` | `dataclass` |
| `datetime` | `datetime`, `timezone` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `logging` | `logging` |
| `re` | `re` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/github_status_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/github_status_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (28) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 44 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [FetchedPullRequest](../entities/FetchedPullRequest.md) | 38 | — | One pull request link as read from GitHub, before anything is locked or saved. |
| [GitHubAnswerError](../entities/GitHubAnswerError.md) | 95 | `ValueError` | GitHub answered, but not with what was asked for. Its message holds nothing from the answer. |
| [GitHubReadsDisabled](../entities/GitHubReadsDisabled.md) | 137 | `PlanningConflict` | A read was refused before any request, because this server is not set up to read GitHub. |
| [GitHubStatusService](../entities/GitHubStatusService.md) | 182 | — | Refresh cached GitHub pull request metadata for external links. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `parse_github_time` | `(value: Any) -> Optional[datetime]` | — | Parse a GitHub ISO timestamp, or None when it is absent or malformed. |
| `payload_merged` | `(payload: dict[str, Any]) -> bool` | — | Whether a pull request payload describes a merged pull request. |
| `_status_error_code` | `(status: int) -> str` | — | — |
| `provider_error_code` | `(error: Exception) -> str` | — | The code of a failed read, from the error itself. |
| `stored_error_code` | `(message: str) -> str` | — | The code of a stored error sentence, for a read whose error object is gone. |
| `_refusal` | `(reads: Optional[GitHubReads]) -> Optional[GitHubReadsDisabled]` | — | — |
| `github_reads_refusal` | *(async)* `(db: AsyncSession) -> Optional[GitHubReadsDisabled]` | — | Why a read would not be sent now, or None; for texts that would otherwise recommend a read. |
