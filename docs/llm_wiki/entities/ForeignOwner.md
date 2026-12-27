# ForeignOwner

**Location:** `backend/app/cli/iteration_release.py:81`
**Kind:** Class
**Bases:** `Stop`, `StaleOwner`
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

Another PM's coordinator owns this journal.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ForeignOwner (backend/app/cli/iteration_release.py)"]
    n1["StaleOwner (backend/app/cli/iteration_release.py)"]
    n2["Stop (backend/app/cli/iteration_release.py)"]
    n3["check_owner (backend/app/cli/iteration_release.py)"]
    n0 --> n1
    n0 --> n2
    n3 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_release.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StaleOwner` | [iteration_release](../modules/iteration_release.md) |
| Base | `Stop` | [iteration_release](../modules/iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `check_owner` | call | [iteration_release](../modules/iteration_release.md) | 1 |
