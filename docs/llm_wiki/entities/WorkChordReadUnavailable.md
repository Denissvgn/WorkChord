# WorkChordReadUnavailable

**Location:** `backend/app/cli/iteration_publish.py:36`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_publish](../modules/iteration_publish.md)

## Description

A worker read failed without spending an operation attempt.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkChordReadUnavailable (backend/app/cli/iteration_publish.py)"]
    n1["Hold"]
    n2["WorkChordClient.get (backend/app/cli/iteration_publish.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_publish.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_publish](../modules/iteration_publish.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `WorkChordClient.get` | call | [iteration_publish](../modules/iteration_publish.md) | 2 |
