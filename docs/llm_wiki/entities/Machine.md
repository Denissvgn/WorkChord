# Machine

**Location:** `backend/tests/test_iteration_delivery.py:78`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_delivery](../modules/test_iteration_delivery.md)

## Description

One coordinator host: a clean checkout, profiles beside its hooks, and its own state directory.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(fleet, name, installation)` | — | — |
| `write_profiles` | `(*, stages = '["plan", "merge", "deploy"]', runner = None, installation = None, runtimes = '', hook = f'{HOOKS}/release-hook')` | — | — |
| `deliveries` | `()` | `@property` | — |
| `journal` | `()` | `@property` | — |
| `args` | `(*extra, generation = None)` | — | — |
| `run` | `(*extra, generation = None)` | — | — |
| `decision` | `(stage, release = 10, **extra)` | — | — |
| `start` | `(release, commit)` | — | Cut and tag another release; its deployment then needs only the returned decision. |
| `task_journal` | `(task_id = 1, stage = 'accepted', name = None, **changes)` | — | The delivery journal the supervisor leaves behind for one task. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Machine (backend/tests/test_iteration_delivery.py)"]
    n1["Fleet.__init__ (backend/tests/test_iteration_delivery.py)"]
    n1 --> n0
    click n0 "../modules/test_iteration_delivery.md"
    click n1 "../modules/test_iteration_delivery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_delivery](../modules/test_iteration_delivery.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Fleet.__init__` | call | [test_iteration_delivery](../modules/test_iteration_delivery.md) | 1 |
