# IterationFacts

**Location:** `backend/app/services/task_status_service.py:733`
**Kind:** Class
**Bases:** —
**Module:** [task_status_service](../modules/task_status_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What a schedule refusal needs to know about all the tasks of one iteration, read in one statement.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `closed` | `bool` | *required* | — |
| `owner` | `int \| None` | *required* | — |
| `projects` | `frozenset` | *required* | — |
| `written` | `frozenset` | *required* | — |
| `written_with_reason` | `frozenset` | *required* | — |
| `releasable` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationFacts (backend/app/services/task_status_service.py)"]
    n1["iteration_facts (backend/app/services/task_status_service.py)"]
    n2["may_schedule (backend/app/services/task_status_service.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/task_status_service.md"
    click n1 "../modules/task_status_service.md"
    click n2 "../modules/task_status_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_status_service](../modules/task_status_service.md) | 0 | `closed`, `owner`, `projects`, `releasable`, `written`, `written_with_reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_facts` | call | [task_status_service](../modules/task_status_service.md) | 1 |
| `iteration_facts` | type_reference | [task_status_service](../modules/task_status_service.md) | — |
| `may_schedule` | type_reference | [task_status_service](../modules/task_status_service.md) | — |
