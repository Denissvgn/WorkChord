# task_root_blocker_service Module

**Path:** `backend/app/services/task_root_blocker_service.py`

## Description

Find the task at the end of a dependency chain that is blocked for its own reason.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_postponement` | `TaskReactivationRequirement` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.language_service` | `localized`, `resolve_runtime_ui_language` |
| `app.services.task_postponement_service` | `open_postponement` |
| `app.services.task_status_service` | `schedule_refusal` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/task.py"]
    n1["backend/app/models/task_postponement.py"]
    n2["backend/app/services/delivery_dependency_service.py"]
    n3["backend/app/services/language_service.py"]
    n4["backend/app/services/task_bulk_operation_service.py"]
    n5["backend/app/services/task_domain_service.py"]
    n6["backend/app/services/task_postponement_service.py"]
    n7["backend/app/services/task_root_blocker_service.py"]
    n8["backend/app/services/task_status_service.py"]
    n9["backend/tests/test_start_on_accepted_prerequisite.py"]
    n10["backend/tests/test_start_without_dates.py"]
    n11["backend/tests/test_task_root_blocker.py"]
    n2 --> n0
    n4 --> n0
    n4 --> n3
    n4 --> n7
    n4 --> n8
    n5 --> n0
    n5 --> n2
    n5 --> n6
    n5 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n5
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n6
    n7 --> n8
    n8 --> n0
    n8 --> n2
    n8 --> n3
    n8 --> n7
    n9 --> n0
    n9 --> n2
    n9 --> n5
    n9 --> n7
    n10 --> n0
    n10 --> n2
    n10 --> n4
    n10 --> n7
    n10 --> n8
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n4
    n11 --> n5
    n11 --> n7
    click n0 "../modules/models_task.md"
    click n1 "../modules/models_task_postponement.md"
    click n2 "../modules/delivery_dependency_service.md"
    click n3 "../modules/language_service.md"
    click n4 "../modules/task_bulk_operation_service.md"
    click n5 "../modules/task_domain_service.md"
    click n6 "../modules/task_postponement_service.md"
    click n7 "../modules/task_root_blocker_service.md"
    click n8 "../modules/task_status_service.md"
    click n9 "../modules/test_start_on_accepted_prerequisite.md"
    click n10 "../modules/test_start_without_dates.md"
    click n11 "../modules/test_task_root_blocker.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [task_bulk_operation_service](../modules/task_bulk_operation_service.md) |
| Inbound | [task_domain_service](../modules/task_domain_service.md) |
| Inbound | [task_status_service](../modules/task_status_service.md) |
| Inbound | [test_start_on_accepted_prerequisite](../modules/test_start_on_accepted_prerequisite.md) |
| Inbound | [test_start_without_dates](../modules/test_start_without_dates.md) |
| Inbound | [test_task_root_blocker](../modules/test_task_root_blocker.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [models_task_postponement](../modules/models_task_postponement.md) |
| Outbound | [delivery_dependency_service](../modules/delivery_dependency_service.md) |
| Outbound | [language_service](../modules/language_service.md) |
| Outbound | [task_postponement_service](../modules/task_postponement_service.md) |
| Outbound | [task_status_service](../modules/task_status_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskRootBlockerService](../entities/TaskRootBlockerService.md) | 21 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `root_blocker_suffix` | `(root, language = 'en')` | — | Sentence appended to a refusal that names the root blocker. |
