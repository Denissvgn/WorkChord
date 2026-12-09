# release_service Module

**Path:** `backend/app/services/release_service.py`

## Description

Release service for project-scoped shipping records.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority`, `require_project` |
| `app.commands` | `PlanningConflict`, `commit_or_flush` |
| `app.models.agent` | `TaskEvent` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release`, `ReleaseHistoryEntry`, `ReleaseStatus`, `release_tasks` |
| `app.models.task` | `Task` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.release` | `ReleaseArchiveRequest`, `ReleaseCreateRequest`, `ReleaseMoveRequest`, `ReleaseUpdateRequest` |
| `app.services.external_link_service` | `ExternalLinkConflictError`, `ExternalLinkService` |
| `app.services.outbound_webhook_service` | `emit_outbound_webhook_event` |
| `app.services.task_service` | `TaskService` |
| `app.services.work_metrics` | `scoped_metric_tasks`, `aggregate_metrics`, `scoped_metric_tasks` |
| `app.utils.not_found` | `NotFoundError` |
| `app.utils.time` | `utc_now` |
| `dataclasses` | `dataclass` |
| `datetime` | `datetime` |
| `sqlalchemy` | `func`, `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `selectinload` |
| `typing` | `Any`, `Optional`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/release_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/release_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (16) |
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 30 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ReleasePublicationResult](../entities/ReleasePublicationResult.md) | 35 | — | What recording a published GitHub release did to one WorkChord release. |
| [ReleaseRefusal](../entities/ReleaseRefusal.md) | 43 | `PlanningConflict` | An explicit, machine-readable refusal of a release move, archive or lookup. |
| [ReleaseService](../entities/ReleaseService.md) | 64 | — | Service for release CRUD and task link validation. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `normalize_release_version` | `(version: Optional[str]) -> str` | — | The comparison key for a release version: trimmed and case-insensitive. |
