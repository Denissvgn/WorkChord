# task_hierarchy_service Module

**Path:** `backend/app/services/task_hierarchy_service.py`

## Description

The read-only collaborator owns bounded graph queries, dependency hydration, parent/cycle checks and deterministic tree assembly. An authorized ID-only preflight rejects oversized graphs before relationship hydration while preserving the same bounds and conflict policy. Its caller supplies owner-name hydration and retains transaction, authorization and mutation ownership. TaskService preserves its facade and the legacy integrity-error import.

Read-only ownership of bounded task graph hydration and integrity checks.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.request_source` | `RequestSourceLink` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMember` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_ITERATION_TREE_TASKS` |
| `sqlalchemy` | `select` |
| `sqlalchemy.orm` | `attributes`, `selectinload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/request_source.py"]
    n1["backend/app/models/task.py"]
    n2["backend/app/models/team_member.py"]
    n3["backend/app/query_limits.py"]
    n4["backend/app/services/task_domain_service.py"]
    n5["backend/app/services/task_hierarchy_service.py"]
    n6["backend/app/services/task_postponement_service.py"]
    n7["backend/app/services/task_reactivation_service.py"]
    n8["backend/app/services/task_service.py"]
    n9["backend/app/services/task_status_service.py"]
    n10["backend/tests/test_task_pagination.py"]
    n0 --> n1
    n1 --> n0
    n1 --> n2
    n2 --> n1
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n8
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n6 --> n1
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n7 --> n1
    n7 --> n5
    n7 --> n6
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n9
    n9 --> n1
    n9 --> n3
    n9 --> n5
    n9 --> n7
    n9 --> n8
    n10 --> n1
    n10 --> n3
    n10 --> n5
    n10 --> n8
    click n0 "../modules/models_request_source.md"
    click n1 "../modules/models_task.md"
    click n2 "../modules/team_member.md"
    click n3 "../modules/query_limits.md"
    click n4 "../modules/task_domain_service.md"
    click n5 "../modules/task_hierarchy_service.md"
    click n6 "../modules/task_postponement_service.md"
    click n7 "../modules/task_reactivation_service.md"
    click n8 "../modules/task_service.md"
    click n9 "../modules/task_status_service.md"
    click n10 "../modules/test_task_pagination.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [task_domain_service](../modules/task_domain_service.md) |
| Inbound | [task_postponement_service](../modules/task_postponement_service.md) |
| Inbound | [task_reactivation_service](../modules/task_reactivation_service.md) |
| Inbound | [task_service](../modules/task_service.md) |
| Inbound | [task_status_service](../modules/task_status_service.md) |
| Inbound | [test_task_pagination](../modules/test_task_pagination.md) |
| Outbound | [models_request_source](../modules/models_request_source.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [query_limits](../modules/query_limits.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskTreeIntegrityError](../entities/TaskTreeIntegrityError.md) | 9 | `ValueError` | Raised when persisted task parent links cannot form a valid iteration tree. |
| [TaskHierarchyService](../entities/TaskHierarchyService.md) | 13 | — | — |
