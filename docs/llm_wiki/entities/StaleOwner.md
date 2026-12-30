# StaleOwner

**Location:** `backend/app/cli/iteration_release.py:77`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

A newer coordinator owns this work; this process must not write anything.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["StaleOwner (backend/app/cli/iteration_release.py)"]
    n1["Hold"]
    n2["ForeignOwner (backend/app/cli/iteration_release.py)"]
    n3["SavedWork._answer (backend/app/cli/iteration_recovery.py)"]
    n4["_read_target (backend/app/cli/iteration_release.py)"]
    n5["check_owner (backend/app/cli/iteration_release.py)"]
    n6["backend/tests/test_iteration_release_target.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/iteration_release.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/iteration_recovery.md"
    click n4 "../modules/iteration_release.md"
    click n5 "../modules/iteration_release.md"
    click n6 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |
| Subclass | `ForeignOwner` | [iteration_release](../modules/iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SavedWork._answer` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `_read_target` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `check_owner` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `test_iteration_release_target` | import | [test_iteration_release_target](../modules/test_iteration_release_target.md) | — |
