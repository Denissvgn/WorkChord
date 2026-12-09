# task_recovery_service Module

**Path:** `backend/app/services/task_recovery_service.py`

## Description

Version allocation shared by scheduled and project-backlog recovery.

Scheduled and backlog restoration share a version allocator under the owning scope lock. It advances above the saved version, live task, retained history and durable deletion fence. Current progress and acceptance are cleared; immutable history survives. A deleted task without a reliable deletion fence returns snapshot_version_history_unknown (409), requiring recovery from a complete matching database backup.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `current_command` |
| `app.models.recovery` | `TaskDeletionFence` |
| `app.models.task_brief` | `TaskBriefRevision`, `TaskProgressRecord`, `TaskReviewRecord` |
| `app.services.task_service` | `TaskService` |
| `sqlalchemy` | `func`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/commands.py"]
    n2["backend/app/models/recovery.py"]
    n3["backend/app/models/task_brief.py"]
    n4["backend/app/services/backlog_snapshot_service.py"]
    n5["backend/app/services/snapshot_service.py"]
    n6["backend/app/services/task_recovery_service.py"]
    n7["backend/app/services/task_service.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n5
    n1 --> n7
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n6
    n5 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n7
    n7 --> n0
    n7 --> n1
    n7 --> n4
    n7 --> n5
    click n0 "../modules/app_authority.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/recovery.md"
    click n3 "../modules/models_task_brief.md"
    click n4 "../modules/backlog_snapshot_service.md"
    click n5 "../modules/snapshot_service.md"
    click n6 "../modules/task_recovery_service.md"
    click n7 "../modules/task_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [backlog_snapshot_service](../modules/backlog_snapshot_service.md) |
| Inbound | [snapshot_service](../modules/snapshot_service.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [recovery](../modules/recovery.md) |
| Outbound | [models_task_brief](../modules/models_task_brief.md) |
| Outbound | [task_service](../modules/task_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `reserve_restored_task_version` | *(async)* `(db, task_id, task, saved_version)` | — | Restore strictly above every retained fence inside the scope's locked command. |
