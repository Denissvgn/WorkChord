# DispatchUnavailable

**Location:** `backend/app/cli/iteration_supervisor.py:54`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

## Description

The operation has no remaining dispatch attempt.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(action)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DispatchUnavailable (backend/app/cli/iteration_supervisor.py)"]
    n1["Hold"]
    n2["Journal.check_dispatch (backend/app/cli/iteration_supervisor.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Journal.check_dispatch` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
