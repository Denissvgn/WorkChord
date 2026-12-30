# task_bulk_operation_service Module

**Path:** `backend/app/services/task_bulk_operation_service.py`

## Description

Selected-task bulk operation orchestration.

Bulk preview returns original task and iteration revisions. Apply validates those observations before modifying selected work, and any failed item rejects the whole command. Preview defaults are preserved by the request transaction owner; supplied stale revisions cannot be retried as an unchanged plan.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `lock_iterations` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task`, `TaskStatus` |
| `app.schemas.task` | `TaskBulkOperationRequest`, `TaskBulkOperationResponse`, `TaskBulkOperationResult`, `TaskResponse`, `TaskUpdate` |
| `app.schemas.team` | `AssigneeRecommendationResponse` |
| `app.services.agent_work_service` | `AgentHeldWorkConflict` |
| `app.services.assignee_recommendation_service` | `AssigneeRecommendationService` |
| `app.services.delivery_merge_gate` | `DeliveryMergePending`, `require_merged_delivery` |
| `app.services.language_service` | `backend_error_message`, `incomplete_dependency_message`, `invalid_status_transition_message`, `localized`, `resolve_runtime_ui_language` |
| `app.services.operating_teams` | `require_assignee` |
| `app.services.task_root_blocker_service` | `TaskRootBlockerService`, `root_blocker_suffix` |
| `app.services.task_routing_service` | `RoutingConsistencyConflict`, `check_routing`, `routing_check_for` |
| `app.services.task_service` | `TaskService` |
| `app.services.task_status_service` | `require_start_checks`, `schedule_refusal` |
| `fastapi` | `HTTPException`, `status` |
| `json` | `json` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_bulk_operation_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/task_bulk_operation_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (4) |
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskBulkOperationService](../entities/TaskBulkOperationService.md) | 36 | — | Validate, preview, and apply selected-task bulk operations. |
