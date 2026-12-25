# task Module

**Path:** `backend/app/schemas/task.py`

## Description

Text import requests accept an optional expected iteration revision, and task text context returns the text with the observed revision. Legacy dependency creation accepts an optional expected task version; runtime strict policy determines whether omitted optimistic inputs are rejected.

Task schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict` |
| `app.schemas.delivery_evidence` | `DeliveryEvidence` |
| `app.schemas.external_link` | `ExternalLinkResponse` |
| `app.schemas.merge_approval` | `AgentMergeApprovalReceipt` |
| `app.schemas.task_approval` | `OwnerApprovalWait` |
| `app.schemas.task_brief` | `TaskBrief` |
| `app.schemas.task_routing` | `RoutingCheck`, `RoutingResolution` |
| `app.schemas.team` | `AssigneeRecommendationResponse` |
| `app.schemas.work_metrics` | `TaskMetricSignals` |
| `app.utils.source_link_policy` | `SourceLinkRefused`, `normalize_source_link` |
| `datetime` | `date`, `datetime` |
| `enum` | `Enum` |
| `pydantic` | `BaseModel`, `Field`, `PrivateAttr`, `field_validator`, `model_validator` |
| `typing` | `Any`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/task.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/schemas_task.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (56) |
| Inbound | `scripts` (1) |
| Outbound | `backend` (10) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 67 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TaskStatus](../entities/schemas_task_TaskStatus.md) | Enum | 33 | `str`, `Enum` | Task status enumeration for work tracking. |
| [TaskCreate](../entities/schemas_task_TaskCreate.md) | Pydantic model | 44 | `BaseModel` | Schema for creating a task. |
| [TaskUpdate](../entities/schemas_task_TaskUpdate.md) | Pydantic model | 76 | `BaseModel` | Schema for updating a task. |
| [TaskDependencyCreate](../entities/TaskDependencyCreate.md) | Pydantic model | 123 | `BaseModel` | Schema for creating a task dependency. |
| [TaskReorder](../entities/TaskReorder.md) | Pydantic model | 129 | `BaseModel` | Schema for reordering tasks. |
| [TaskMoveRequest](../entities/schemas_task_TaskMoveRequest.md) | Pydantic model | 138 | `BaseModel` | Schema for moving a task subtree to another iteration. |
| [TaskAssignee](../entities/schemas_task_TaskAssignee.md) | Pydantic model | 147 | `BaseModel` | Brief assignee info for task. |
| [TaskClaimedBy](../entities/schemas_task_TaskClaimedBy.md) | Pydantic model | 160 | `BaseModel` | Brief agent info for task claim state. |
| [TaskProject](../entities/schemas_task_TaskProject.md) | Pydantic model | 170 | `BaseModel` | Brief project info for task. |
| [TaskMilestone](../entities/schemas_task_TaskMilestone.md) | Pydantic model | 181 | `BaseModel` | Brief milestone info for task. |
| [TaskAgentReadinessCriterion](../entities/schemas_task_TaskAgentReadinessCriterion.md) | Pydantic model | 193 | `BaseModel` | One deterministic criterion used for agent-readiness evaluation. |
| [TaskAgentReadiness](../entities/schemas_task_TaskAgentReadiness.md) | Pydantic model | 201 | `BaseModel` | Computed advisory readiness for agent execution. |
| [PrerequisiteAcceptanceFlag](../entities/schemas_task_PrerequisiteAcceptanceFlag.md) | Pydantic model | 218 | `BaseModel` | A prerequisite this work started on while it was accepted, awaiting merge, whose acceptance later changed. |
| [RetainedWork](../entities/RetainedWork.md) | Pydantic model | 230 | `BaseModel` | A released attempt with output awaiting a new, authorized delivery. |
| [TaskResponse](../entities/TaskResponse.md) | Pydantic model | 251 | `TaskMetricSignals` | Schema for task response. |
| [TaskMerge](../entities/TaskMerge.md) | Pydantic model | 367 | `BaseModel` | Request schema for merging tasks under a new parent. |
| [TaskUnmerge](../entities/TaskUnmerge.md) | Pydantic model | 376 | `BaseModel` | Request schema for unmerging a parent task. |
| [TaskBulkAction](../entities/schemas_task_TaskBulkAction.md) | Type alias | 383 | `Literal['set_assignee', 'clear_assignee', 'auto_assign', 'set_project', 'clear_project', 'set_milestone', 'clear_milestone', 'set_priority', 'add_labels', 'remove_labels', 'set_flags', 'change_status', 'delete']` | — |
| [TaskBulkOutcome](../entities/schemas_task_TaskBulkOutcome.md) | Type alias | 399 | `Literal['updated', 'deleted', 'skipped', 'failed', 'would_update', 'would_delete']` | — |
| [TaskBulkOperationRequest](../entities/schemas_task_TaskBulkOperationRequest.md) | Pydantic model | 402 | `BaseModel` | Request schema for selected-task bulk operations. |
| [TaskBulkOperationResult](../entities/schemas_task_TaskBulkOperationResult.md) | Pydantic model | 412 | `BaseModel` | Per-task result returned by a selected-task bulk operation. |
| [TaskBulkOperationResponse](../entities/schemas_task_TaskBulkOperationResponse.md) | Pydantic model | 428 | `BaseModel` | Response for selected-task bulk operations. |
| [TaskImportDestination](../entities/schemas_task_TaskImportDestination.md) | Type alias | 439 | `Literal['tasks', 'triage', 'auto']` | — |
| [TasksImportRequest](../entities/schemas_task_TasksImportRequest.md) | Pydantic model | 442 | `BaseModel` | Request for importing tasks from text. |
| [TaskTextContext](../entities/schemas_task_TaskTextContext.md) | Pydantic model | 457 | `BaseModel` | One text editing base and its observed iteration revision. |
| [TaskImportTriageItemResponse](../entities/TaskImportTriageItemResponse.md) | Pydantic model | 464 | `BaseModel` | Triage item shape returned by task import endpoints. |
| [TasksImportResponse](../entities/schemas_task_TasksImportResponse.md) | Pydantic model | 489 | `BaseModel` | Response for task import. |
| [TaskStatusChange](../entities/TaskStatusChange.md) | Pydantic model | 498 | `BaseModel` | Request for changing task status. |
| [TaskStatusLogResponse](../entities/TaskStatusLogResponse.md) | Pydantic model | 510 | `BaseModel` | Response for task status log entry. |
| [TaskStatusStats](../entities/schemas_task_TaskStatusStats.md) | Pydantic model | 523 | `BaseModel` | Response for status transition statistics (aggregated). |
| [CascadeUpdateInfo](../entities/schemas_task_CascadeUpdateInfo.md) | Pydantic model | 530 | `BaseModel` | Information about cascading date updates. |
| [TaskStatusChangeResponse](../entities/schemas_task_TaskStatusChangeResponse.md) | Pydantic model | 540 | `BaseModel` | Response for status change with cascade info. |
| [TaskBatchUpdateItem](../entities/schemas_task_TaskBatchUpdateItem.md) | Pydantic model | 547 | `BaseModel` | Schema for a single task update item in a batch. |
| [TaskBatchUpdateRequest](../entities/schemas_task_TaskBatchUpdateRequest.md) | Pydantic model | 555 | `BaseModel` | Schema for updating multiple tasks in a single request. |
| [TaskBatchUpdateResponseItem](../entities/schemas_task_TaskBatchUpdateResponseItem.md) | Pydantic model | 562 | `BaseModel` | Schema for a single task update response inside a batch response. |
| [TaskBatchUpdateResponse](../entities/schemas_task_TaskBatchUpdateResponse.md) | Pydantic model | 569 | `BaseModel` | Response schema for a batch task update. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_normalize_optional_url` | `(value: Optional[str]) -> Optional[str]` | — | — |
