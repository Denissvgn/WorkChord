# PublicationConflict

**Location:** `backend/app/cli/iteration_supervisor.py:42`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

## Description

An observed publication conflict requiring coordinator reconciliation.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PublicationConflict (backend/app/cli/iteration_supervisor.py)"]
    n1["Hold"]
    n2["_check_pr (backend/app/cli/iteration_supervisor.py)"]
    n3["_confirm_prerequisite_merges (backend/app/cli/iteration_supervisor.py)"]
    n4["_confirm_saved_work (backend/app/cli/iteration_supervisor.py)"]
    n5["_note_saved_work (backend/app/cli/iteration_supervisor.py)"]
    n6["_prerequisite_reader (backend/app/cli/iteration_supervisor.py)"]
    n7["_publish_candidate (backend/app/cli/iteration_supervisor.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
    click n3 "../modules/iteration_supervisor.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/iteration_supervisor.md"
    click n7 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_pr` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `_confirm_prerequisite_merges` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 3 |
| `_confirm_saved_work` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 3 |
| `_note_saved_work` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `_prerequisite_reader` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `_publish_candidate` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 8 |
