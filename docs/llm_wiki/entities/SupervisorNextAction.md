# SupervisorNextAction

**Location:** `backend/app/cli/iteration_supervisor.py:33`
**Kind:** Class
**Bases:** `Exception`
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

## Description

A read-only inspection reached an action that requires resume.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(action, blocker = None, *, if_action_fails = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupervisorNextAction (backend/app/cli/iteration_supervisor.py)"]
    n1["Exception"]
    n2["_attach_published_branch (backend/app/cli/iteration_supervisor.py)"]
    n3["_confirm_submission (backend/app/cli/iteration_supervisor.py)"]
    n4["_merge (backend/app/cli/iteration_supervisor.py)"]
    n5["_record_merge (backend/app/cli/iteration_supervisor.py)"]
    n6["_recover_submission (backend/app/cli/iteration_supervisor.py)"]
    n7["_renew (backend/app/cli/iteration_supervisor.py)"]
    n8["Journal.dispatch (backend/app/cli/iteration_supervisor.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
    click n3 "../modules/iteration_supervisor.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/iteration_supervisor.md"
    click n7 "../modules/iteration_supervisor.md"
    click n8 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_attach_published_branch` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_confirm_submission` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_merge` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_record_merge` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_recover_submission` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_renew` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `Journal.dispatch` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
