# task_merge_approval Module

**Path:** `backend/app/models/task_merge_approval.py`

## Description

An independent approval recorded while the work's delivery pull request is not yet merged.

The reviewer's pass for the exact submitted candidate is kept here without
closing the task. Once WorkChord observes a provider-confirmed merge of that
same candidate into the intended target, an agent reviewer closes the task from
this receipt, and a person's or operator's approval closes it when the merge is
verified. A receipt whose task context changed after the approval is stale and
can never close the task.

``approver_kind`` says who approved: ``agent`` (an assigned verifier, with its
assignment and actor), ``person`` (the independent reviewer, attributed by
principal) or ``operator`` (an accountable review override, attributed by
principal and with its recorded reason).

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `sqlalchemy` | `CheckConstraint`, `ForeignKey`, `Integer`, `JSON`, `String`, `Text` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/models/__init__.py"]
    n2["backend/app/models/task_merge_approval.py"]
    n3["backend/app/services/accepted_prerequisites.py"]
    n4["backend/app/services/agent_work_service.py"]
    n5["backend/app/services/merge_approval_service.py"]
    n6["backend/app/utils/time.py"]
    n7["backend/tests/migrations/test_person_merge_approval_migration.py"]
    n8["backend/tests/test_delivery_merge_gate.py"]
    n9["backend/tests/test_demo_workspace.py"]
    n10["backend/tests/test_held_acceptance.py"]
    n11["backend/tests/test_start_on_accepted_prerequisite.py"]
    n1 --> n2
    n2 --> n0
    n2 --> n6
    n3 --> n2
    n3 --> n5
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n5 --> n2
    n5 --> n3
    n5 --> n6
    n7 --> n2
    n7 --> n6
    n8 --> n0
    n8 --> n2
    n8 --> n6
    n9 --> n0
    n9 --> n2
    n9 --> n6
    n10 --> n0
    n10 --> n2
    n10 --> n8
    n11 --> n2
    n11 --> n3
    n11 --> n6
    click n0 "../modules/app_database.md"
    click n1 "../modules/models___init__.md"
    click n2 "../modules/task_merge_approval.md"
    click n3 "../modules/accepted_prerequisites.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/merge_approval_service.md"
    click n6 "../modules/time.md"
    click n7 "../modules/test_person_merge_approval_migration.md"
    click n8 "../modules/test_delivery_merge_gate.md"
    click n9 "../modules/test_demo_workspace.md"
    click n10 "../modules/test_held_acceptance.md"
    click n11 "../modules/test_start_on_accepted_prerequisite.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [accepted_prerequisites](../modules/accepted_prerequisites.md) |
| Inbound | [agent_work_service](../modules/agent_work_service.md) |
| Inbound | [merge_approval_service](../modules/merge_approval_service.md) |
| Inbound | [test_person_merge_approval_migration](../modules/test_person_merge_approval_migration.md) |
| Inbound | [test_delivery_merge_gate](../modules/test_delivery_merge_gate.md) |
| Inbound | [test_demo_workspace](../modules/test_demo_workspace.md) |
| Inbound | [test_held_acceptance](../modules/test_held_acceptance.md) |
| Inbound | [test_start_on_accepted_prerequisite](../modules/test_start_on_accepted_prerequisite.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskMergeApproval](../entities/TaskMergeApproval.md) | 26 | `Base` | — |
