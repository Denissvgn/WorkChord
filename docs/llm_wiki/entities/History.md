# History

**Location:** `backend/app/cli/iteration_delivery.py:506`
**Kind:** Class
**Bases:** —
**Module:** [iteration_delivery](../modules/iteration_delivery.md)

## Description

What the journals of this host prove about deployed work; derived on every pass and never stored.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(setup, provider)` | — | — |
| `_task_journal` | `(journal)` | — | — |
| `_release_journal` | `(journal)` | — | — |
| `_merge` | `(task_id, target, url, commit)` | — | — |
| `_accepted_merges` | `(task, targets)` | — | The merges into a release target that WorkChord links or a journal recorded, and the pull requests left out. |
| `_holds` | `(release, commit)` | — | — |
| `settle` | `(task, *, accepted = True)` | — | Why this accepted task is not deployed yet, or None when it is; and its pull requests that do not count. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["History (backend/app/cli/iteration_delivery.py)"]
    n1["_pass (backend/app/cli/iteration_delivery.py)"]
    n1 --> n0
    click n0 "../modules/iteration_delivery.md"
    click n1 "../modules/iteration_delivery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_delivery](../modules/iteration_delivery.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_pass` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
