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
    n0["backend"]
    n1["backend/app/models/task_merge_approval.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/task_merge_approval.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (11) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskMergeApproval](../entities/TaskMergeApproval.md) | 26 | `Base` | — |
