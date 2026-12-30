# Reader

**Location:** `backend/app/cli/iteration_recovery.py:814`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

## Description

What one pass reads for every task: the PM's session, the operator's reads, Git and GitHub.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(setup, writer, clients)` | — | — |
| `base` | `()` | — | The target branch: the one the repository profile names, else the remote's default branch. |
| `linking` | `(task_id, branch)` | — | The other tasks of the project that link this branch or one of its pull requests. |
| `today` | `()` | `@staticmethod` | — |
| `runtime_of` | `(run)` | `@staticmethod` | — |
| `items` | *(async)* `()` | — | Every entry of the recovery list that belongs to this project and iteration. |
| `_ours` | `(item)` | — | — |
| `held` | *(async)* `(exc, task)` | — | The line for a check that did not pass, with its own reason and owner. |
| `prerequisites` | `(task)` | — | What the task waits for and who acts, or None. |
| `startable` | `(task_id)` | — | Whether WorkChord would let the worker begin now. It names the cause to nobody but the worker. |
| `assignment` | *(async)* `(number, task_id)` | — | An execution assignment as the PM may read it, with its earliest start. |
| `quota_end` | *(async)* `(actor_id)` | — | When WorkChord expects the limit of this actor to end, if it says so. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Reader (backend/app/cli/iteration_recovery.py)"]
    n1["survey (backend/app/cli/iteration_recovery.py)"]
    n1 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 12 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `survey` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
