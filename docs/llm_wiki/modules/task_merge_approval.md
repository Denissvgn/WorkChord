# task_merge_approval Module

**Path:** `backend/app/models/task_merge_approval.py`

## Description

An independent approval recorded while the work's delivery pull request is not yet merged.

The reviewer's pass for the exact submitted candidate is kept here without
closing the task. Once WorkChord observes a provider-confirmed merge of that
same candidate into the intended target, the reviewer closes the task from this
receipt. A receipt whose task context changed after the approval is stale and
can never close the task.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `sqlalchemy` | `ForeignKey`, `Integer`, `JSON`, `String`, `Text` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/models/__init__.py"]
    n2["backend/app/models/task_merge_approval.py"]
    n3["backend/app/services/agent_work_service.py"]
    n4["backend/app/services/merge_approval_service.py"]
    n5["backend/app/utils/time.py"]
    n6["backend/tests/test_delivery_merge_gate.py"]
    n1 --> n2
    n2 --> n0
    n2 --> n5
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n4 --> n2
    n4 --> n5
    n6 --> n0
    n6 --> n2
    n6 --> n5
    click n0 "../modules/app_database.md"
    click n1 "../modules/models___init__.md"
    click n2 "../modules/task_merge_approval.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/merge_approval_service.md"
    click n5 "../modules/time.md"
    click n6 "../modules/test_delivery_merge_gate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [agent_work_service](../modules/agent_work_service.md) |
| Inbound | [merge_approval_service](../modules/merge_approval_service.md) |
| Inbound | [test_delivery_merge_gate](../modules/test_delivery_merge_gate.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskMergeApproval](../entities/TaskMergeApproval.md) | 20 | `Base` | — |
