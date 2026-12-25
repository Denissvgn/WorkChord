# pipeline_read_service Module

**Path:** `backend/app/services/pipeline_read_service.py`

## Description

Classify Pipeline work and load only the response graphs a reader requests.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.iteration` | `Iteration` |
| `app.models.label` | `Label`, `LabelGroup` |
| `app.models.task` | `Task`, `TaskDependency`, `TaskStatus` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.agent` | `AgentPipelinePage`, `AgentPipelinePageQuery`, `AgentPipelineRecoveryTask`, `AgentPipelineStage`, `AgentReworkHandoff` |
| `app.schemas.task` | `TaskResponse` |
| `app.services` | `task_approval_service` |
| `app.services.agent_readiness` | `evaluate_agent_readiness` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.delivery_merge_gate` | `merge_hold` |
| `app.services.pipeline_filters` | `has_task_filters`, `task_matches_pipeline_filters` |
| `app.services.review_provenance` | `ReworkReadCache` |
| `app.services.task_service` | `TaskService` |
| `app.services.work_metrics` | `effective_work_flags`, `effectively_deferred_ids` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `dataclasses` | `dataclass` |
| `datetime` | `datetime` |
| `hashlib` | `sha256` |
| `json` | `json` |
| `sqlalchemy` | `select`, `tuple_` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `selectinload` |
| `typing` | `get_args` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/pipeline_read_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/pipeline_read_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (19) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [InvalidPipelineCursor](../entities/InvalidPipelineCursor.md) | 37 | `ValueError` | A continuation cursor belongs to a different stage or filter set. |
| [_ColumnTask](../entities/ColumnTask.md) | 42 | — | — |
| [PipelineReadService](../entities/PipelineReadService.md) | 54 | — | — |
