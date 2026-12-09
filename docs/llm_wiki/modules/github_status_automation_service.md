# github_status_automation_service Module

**Path:** `backend/app/services/github_status_automation_service.py`

## Description

GitHub status automation rule service.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `atomic_command`, `commit_or_flush` |
| `app.models.agent` | `AgentRun`, `TaskEvent` |
| `app.models.github` | `GitHubStatusAutomationRule` |
| `app.models.project` | `Project` |
| `app.models.task` | `TaskStatus` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.github` | `GitHubStatusAutomationResult`, `GitHubStatusAutomationRuleCreate`, `GitHubStatusAutomationRuleUpdate` |
| `app.services.external_link_service` | `current_link_observation` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService`, `pull_merge_matches`, `pull_state` |
| `app.services.identity_service` | `bind_verified_system` |
| `app.services.language_service` | `LanguageCode`, `backend_error_message`, `entity_not_found_message`, `invalid_status_transition_message`, `localized`, `resolve_runtime_ui_language` |
| `app.services.merge_approval_service` | `close_on_verified_merge` |
| `app.services.task_context_revision_service` | `lock_task_context` |
| `app.services.task_service` | `TaskService` |
| `app.services.work_metrics` | `effective_work_flags` |
| `app.utils.github_links` | `pull_request_key` |
| `collections` | `defaultdict` |
| `hashlib` | `sha256` |
| `json` | `json` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/github_status_automation_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/github_status_automation_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (7) |
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_SafeFormatDict](../entities/SafeFormatDict.md) | 80 | `defaultdict` | Leave unknown reason-template placeholders readable. |
| [GitHubStatusAutomationService](../entities/GitHubStatusAutomationService.md) | 87 | — | Manage and apply GitHub status automation rules. |
