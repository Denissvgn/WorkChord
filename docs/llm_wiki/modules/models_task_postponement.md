# task_postponement Module

**Path:** `backend/app/models/task_postponement.py`

## Description

A recorded decision that stopped a task, and what must be true before it resumes.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `date`, `datetime` |
| `sqlalchemy` | `JSON`, `CheckConstraint`, `Date`, `ForeignKey`, `Index`, `Integer`, `String`, `Text`, `text` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/models/task_postponement.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/models_task_postponement.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskPostponement](../entities/TaskPostponement.md) | 18 | `Base` | One postponement of one task, kept after reactivation as its history. |
| [TaskReactivationRequirement](../entities/TaskReactivationRequirement.md) | 66 | `Base` | One condition a postponement waits for. |
