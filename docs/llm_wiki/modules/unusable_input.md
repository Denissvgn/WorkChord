# unusable_input Module

**Path:** `backend/tests/support/unusable_input.py`

## Description

Put a file into every state in which a command cannot read a JSON object from it.

## Imports

| Source | Symbols |
|--------|---------|
| `contextlib` | `contextmanager` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/unusable_input.py"]
    n1["backend/tests/test_iteration_delivery.py"]
    n2["backend/tests/test_iteration_journal_texts.py"]
    n3["backend/tests/test_iteration_release.py"]
    n4["backend/tests/test_iteration_review.py"]
    n5["backend/tests/test_iteration_supervisor.py"]
    n1 --> n0
    n1 --> n3
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/unusable_input.md"
    click n1 "../modules/test_iteration_delivery.md"
    click n2 "../modules/test_iteration_journal_texts.md"
    click n3 "../modules/test_iteration_release.md"
    click n4 "../modules/test_iteration_review.md"
    click n5 "../modules/test_iteration_supervisor.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Inbound | [test_iteration_journal_texts](../modules/test_iteration_journal_texts.md) |
| Inbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Inbound | [test_iteration_review](../modules/test_iteration_review.md) |
| Inbound | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `saved` | `(called, state)` | — | The text for the journal: what the file is for, with its name if it may be named, and what is wrong with it. |
| `shown` | `(path, state)` | — | — |
| `unusable` | `(path, state)` | `@contextmanager` | Give the path of a file in this state, as close to the wanted path as the state allows. Remove it afterwards. |
