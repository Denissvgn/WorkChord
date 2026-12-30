# NewAttempt

**Location:** `backend/app/cli/iteration_recovery.py:1011`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

## Description

What became of a requeue that a decision asked for, read from the task's history.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(reader, packet)` | — | — |
| `find` | *(async)* `()` | — | — |
| `_unknown` | `()` | — | Whether WorkChord says that the task of the decision does not exist. |
| `_find` | *(async)* `()` | — | — |
| `_queued` | *(async)* `(name)` | — | — |
| `_worker` | *(async)* `()` | — | The assigned worker as the roster shows it now, with its default model. |
| `_quota` | *(async)* `()` | — | — |
| `_previews` | `()` | — | — |
| `_preview` | `(binding_id = None, any_version = False)` | — | The newest good execution preview since the requeue. Before the begin it has to be for the task version of now. |
| `_authorized` | `()` | — | Whether the decision covers this assignment, so that the pass may prepare it. |
| `_prepare` | *(async)* `()` | — | Carry the named assessment to the version that the requeue made, and ask for the execution preview. |
| `_carried` | *(async)* `()` | — | The assessment that the decision names, when nothing but the requeue changed the task since. |
| `_ask_preview` | *(async)* `(assessment, actor, binding)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NewAttempt (backend/app/cli/iteration_recovery.py)"]
    n1["_outcome (backend/app/cli/iteration_recovery.py)"]
    n1 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 13 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_outcome` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
