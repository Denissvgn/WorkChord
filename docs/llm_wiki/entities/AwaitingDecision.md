# AwaitingDecision

**Location:** `backend/app/cli/iteration_release.py:100`
**Kind:** Class
**Bases:** `DecisionNeeded`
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
    n1["DecisionNeeded (backend/app/cli/iteration_release.py)"]
    n2["_advance (backend/app/cli/iteration_release.py)"]
    n3["backend/tests/test_iteration_release.py"]
    n4["backend/tests/test_iteration_release_target.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_release.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/test_iteration_release.md"
    click n4 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `DecisionNeeded` | [iteration_release](../modules/iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_advance` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `test_iteration_release` | import | [test_iteration_release](../modules/test_iteration_release.md) | — |
| `test_iteration_release_target` | import | [test_iteration_release_target](../modules/test_iteration_release_target.md) | — |
