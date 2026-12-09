# task_approval_service Module

**Path:** `backend/app/services/task_approval_service.py`

## Description

Record and read an owner's approval of a task, and the start gate a brief can make of it.

Agents cannot post discussion comments, so an owner's approval given elsewhere is
recorded here by a workspace operator or the project's PM agent, on the owner's
instruction and with a reason. The record is advisory: it never changes the task's
status, progress or acceptance and never counts as an independent review. A task
whose brief sets ``owner_approval_gate`` keeps the work that depends on it from
starting until an approval of it is recorded.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority`, `require_project` |
| `app.commands` | `PlanningConflict`, `atomic_command` |
| `app.models.agent` | `AgentActor` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.identity` | `Principal`, `Principal` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_approval` | `TaskApproval` |
| `app.services.task_service` | `TaskService` |
| `app.utils.time` | `utc_now` |
| `dataclasses` | `replace` |
| `datetime` | `timedelta` |
| `sqlalchemy` | `func`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_approval_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/task_approval_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (7) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskApprovalService](../entities/TaskApprovalService.md) | 124 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `approval_gate` | `(task) -> bool` | — | Whether the task's brief names the owner's approval as a start gate for its dependants. |
| `require_approval_recorder` | `(db, project_id)` | — | A workspace operator, or the project's PM agent, records an owner's approval. |
| `recorder_blockers` | `(db, task)` | — | Why an approval could not be recorded on this task now, as action blockers; empty when it can. |
| `record_response` | `(task, approval) -> dict` | — | — |
| `approvals_for` | *(async)* `(db, task, *, limit = MAX_APPROVALS) -> list[dict]` | — | The task's recorded approvals, newest first. |
| `unmet_approval_gates` | *(async)* `(db, task_id) -> list[dict]` | — | The prerequisites of a task that gate its start on an owner's approval that is not recorded yet. |
| `gate_message` | `(waits) -> str` | — | — |
| `require_approval_gates` | *(async)* `(db, task_id) -> None` | — | Refuse a start while a prerequisite's owner-approval gate is not met. |
