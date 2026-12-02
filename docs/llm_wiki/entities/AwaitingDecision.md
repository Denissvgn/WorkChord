# AwaitingDecision

**Location:** `backend/app/cli/iteration_release.py:48`
**Kind:** Class
**Bases:** `Hold`
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

The runner reached a stage that no recorded decision authorizes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(stage: str)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AwaitingDecision (backend/app/cli/iteration_release.py)"]
    n1["Hold"]
    n2["_advance (backend/app/cli/iteration_release.py)"]
    n3["backend/tests/test_iteration_release.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_release.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/test_iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Hold` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_advance` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `test_iteration_release` | import | [test_iteration_release](../modules/test_iteration_release.md) | — |
