# DecisionNeeded

**Location:** `backend/app/cli/iteration_release.py:92`
**Kind:** Class
**Bases:** `Stop`
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

Only a decision of the release approver lets this stage continue.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(stage: str, message: str)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DecisionNeeded (backend/app/cli/iteration_release.py)"]
    n1["Stop (backend/app/cli/iteration_release.py)"]
    n2["AwaitingDecision (backend/app/cli/iteration_release.py)"]
    n3["_commit_decision (backend/app/cli/iteration_release.py)"]
    n4["_deployment (backend/app/cli/iteration_release.py)"]
    n5["_reconcile_hook (backend/app/cli/iteration_release.py)"]
    n6["_record_decision (backend/app/cli/iteration_release.py)"]
    n7["_run_hook (backend/app/cli/iteration_release.py)"]
    n8["_verified_deployment (backend/app/cli/iteration_release.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_release.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/iteration_release.md"
    click n4 "../modules/iteration_release.md"
    click n5 "../modules/iteration_release.md"
    click n6 "../modules/iteration_release.md"
    click n7 "../modules/iteration_release.md"
    click n8 "../modules/iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Stop` | [iteration_release](../modules/iteration_release.md) |
| Subclass | `AwaitingDecision` | [iteration_release](../modules/iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_commit_decision` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_deployment` | call | [iteration_release](../modules/iteration_release.md) | 3 |
| `_reconcile_hook` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_record_decision` | call | [iteration_release](../modules/iteration_release.md) | 3 |
| `_run_hook` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_verified_deployment` | call | [iteration_release](../modules/iteration_release.md) | 1 |
