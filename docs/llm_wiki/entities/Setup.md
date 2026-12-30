# Setup

**Location:** `backend/app/cli/iteration_delivery.py:63`
**Kind:** Class
**Bases:** —
**Module:** [iteration_delivery](../modules/iteration_delivery.md)

## Description

One host's view of the delivery, read from operator-owned profiles and the environment.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(args)` | — | — |
| `check` | `(name, owner, ok, missing, ready = 'ready')` | — | — |
| `secret` | `(name)` | — | — |
| `secrets` | `()` | — | — |
| `read` | `()` | — | Check everything this host can know without the network, and report all of it at once. |
| `_read_instance` | `()` | — | — |
| `_read_host` | `(base)` | — | — |
| `stage_owner` | `(stage)` | — | Who has to add a stage that a profile leaves out; None when every list of both profiles names it. |
| `owns` | `(journal)` | — | Whether a delivery or release journal belongs to this instance, project and repository. |
| `_read_checkout` | `()` | — | — |
| `_read_journals` | `()` | — | — |
| `_read_recovery_decision` | `(path, packet)` | — | — |
| `_read_plan` | `(name, plan, owner)` | — | — |
| `_table` | `(value, key)` | `@staticmethod` | — |
| `release_host` | `(generation, confirm)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Setup (backend/app/cli/iteration_delivery.py)"]
    n1["deliver (backend/app/cli/iteration_delivery.py)"]
    n2["coordinator_pass (backend/tests/test_iteration_review.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_delivery.md"
    click n1 "../modules/iteration_delivery.md"
    click n2 "../modules/test_iteration_review.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_delivery](../modules/iteration_delivery.md) | 15 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `deliver` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `coordinator_pass` | call | [test_iteration_review](../modules/test_iteration_review.md) | 1 |
