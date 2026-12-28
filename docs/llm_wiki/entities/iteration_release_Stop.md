# Stop

**Location:** `backend/app/cli/iteration_release.py:69`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

A hold that names who acts next; any other hold is the coordinator's to reconcile.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str, owner: str, action: str = 'reconcile', *, journal_text: str \| None = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Stop (backend/app/cli/iteration_release.py)"]
    n1["Hold"]
    n2["DecisionNeeded (backend/app/cli/iteration_release.py)"]
    n3["ForeignOwner (backend/app/cli/iteration_release.py)"]
    n4["TaskReopened (backend/app/cli/iteration_release.py)"]
    n5["_run_release (backend/app/cli/iteration_delivery.py)"]
    n6["_check_call (backend/app/cli/iteration_release.py)"]
    n7["_check_status (backend/app/cli/iteration_release.py)"]
    n8["_cut (backend/app/cli/iteration_release.py)"]
    n9["_merged_pulls (backend/app/cli/iteration_release.py)"]
    n10["_refuse_older (backend/app/cli/iteration_release.py)"]
    n11["_scrub (backend/app/cli/iteration_release.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/iteration_release.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/iteration_release.md"
    click n4 "../modules/iteration_release.md"
    click n5 "../modules/iteration_delivery.md"
    click n6 "../modules/iteration_release.md"
    click n7 "../modules/iteration_release.md"
    click n8 "../modules/iteration_release.md"
    click n9 "../modules/iteration_release.md"
    click n10 "../modules/iteration_release.md"
    click n11 "../modules/iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |
| Subclass | `DecisionNeeded` | [iteration_release](../modules/iteration_release.md) |
| Subclass | `ForeignOwner` | [iteration_release](../modules/iteration_release.md) |
| Subclass | `TaskReopened` | [iteration_release](../modules/iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_run_release` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `_check_call` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_check_status` | call | [iteration_release](../modules/iteration_release.md) | 3 |
| `_cut` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_merged_pulls` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_refuse_older` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_scrub` | call | [iteration_release](../modules/iteration_release.md) | 1 |
