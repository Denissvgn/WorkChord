# PassAnswers

**Location:** `backend/app/cli/iteration_reads.py:36`
**Kind:** Class
**Bases:** —
**Module:** [iteration_reads](../modules/iteration_reads.md)

## Description

The successful replies that one selection pass hands from task to task.

A confirmation pass gets one that carries nothing, so each of its reads is sent.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(carry, tally = None)` | — | — |
| `watching` | `(call)` | — | `call`, with each roster and team status compared as it arrives, before anything judges it. |
| `answer` | *(async)* `(path, identity, read, judge, *, current = lambda reply: True)` | — | Judge the held reply for this identity, or send the read. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PassAnswers (backend/app/cli/iteration_reads.py)"]
    n1["select (backend/app/cli/iteration_coordinator.py)"]
    n2["backend/tests/test_iteration_coordinator.py"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_reads.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_reads](../modules/iteration_reads.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `select` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `test_iteration_coordinator` | import | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | — |
