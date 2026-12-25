# task_approval Module

**Path:** `backend/app/models/task_approval.py`

## Description

An owner's approval of a task, recorded by an operator or the project's PM agent.

Agents cannot post discussion comments, so an owner's approval given outside
WorkChord (for example of a design) is recorded here, attributed both to the
person who approved and to whoever recorded it on the owner's instruction, with
the recorder's reason. The record is advisory: it never resolves, closes or
accepts work and never counts as an independent review. When a task's brief
names the owner's approval as a start gate, work that depends on the task starts
only once an approval is recorded.

``recorded_by_kind`` says who recorded it: ``person`` (a signed-in workspace owner
or operator), ``operator_key`` (the operator API key), ``local_operator`` (a
trusted-local browser with confirmed admin access) or ``pm_agent`` (the project's
PM agent).

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `date`, `datetime` |
| `sqlalchemy` | `CheckConstraint`, `Date`, `ForeignKey`, `Integer`, `String`, `Text` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/models/__init__.py"]
    n2["backend/app/models/task_approval.py"]
    n3["backend/app/services/task_approval_service.py"]
    n4["backend/app/utils/time.py"]
    n5["backend/tests/migrations/test_task_approvals_migration.py"]
    n6["backend/tests/test_task_approvals.py"]
    n1 --> n2
    n2 --> n0
    n2 --> n4
    n3 --> n2
    n3 --> n4
    n5 --> n2
    n5 --> n4
    n6 --> n0
    n6 --> n2
    n6 --> n3
    n6 --> n4
    click n0 "../modules/app_database.md"
    click n1 "../modules/models___init__.md"
    click n2 "../modules/models_task_approval.md"
    click n3 "../modules/task_approval_service.md"
    click n4 "../modules/time.md"
    click n5 "../modules/test_task_approvals_migration.md"
    click n6 "../modules/test_task_approvals.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [task_approval_service](../modules/task_approval_service.md) |
| Inbound | [test_task_approvals_migration](../modules/test_task_approvals_migration.md) |
| Inbound | [test_task_approvals](../modules/test_task_approvals.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskApproval](../entities/TaskApproval.md) | 29 | `Base` | — |
