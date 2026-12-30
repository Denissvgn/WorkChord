# Resumption

**Location:** `backend/app/cli/iteration_recovery.py:363`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What the first line of a requeue says, when this command wrote it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `commit` | `str` | *required* | — |
| `run_id` | `int` | *required* | — |
| `branch` | `str \| None` | *required* | — |
| `decision` | `str` | *required* | — |
| `assessment_id` | `int` | *required* | — |
| `runtime` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `line` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Resumption (backend/app/cli/iteration_recovery.py)"]
    n1["resumption (backend/app/cli/iteration_recovery.py)"]
    n2["SavedWork._decision (backend/app/cli/iteration_recovery.py)"]
    n3["LiveWorld.begin_recovery (backend/tests/support/live_saved_work.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
    click n2 "../modules/iteration_recovery.md"
    click n3 "../modules/live_saved_work.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 1 | `assessment_id`, `branch`, `commit`, `decision`, `run_id`, `runtime` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `resumption` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `resumption` | type_reference | [iteration_recovery](../modules/iteration_recovery.md) | — |
| `SavedWork._decision` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `LiveWorld.begin_recovery` | call | [live_saved_work](../modules/live_saved_work.md) | 1 |
