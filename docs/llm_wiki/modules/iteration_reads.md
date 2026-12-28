# iteration_reads Module

**Path:** `backend/app/cli/iteration_reads.py`

## Description

What one coordinator selection pass carries from task to task, and what one poll read.

WorkChord sends a coordinator nothing, so it learns of a change only from the answer to a later
request. A carried answer can therefore propose a task but never support an assignment: before one is
posted, the confirmation pass sends every read itself. A carried answer can still hold a poll, when a quota
window in it ends after a task has taken it over.

## Imports

| Source | Symbols |
|--------|---------|
| `contextlib` | `contextmanager` |
| `json` | `json` |
| `re` | `re` |
| `time` | `time` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_coordinator.py"]
    n1["backend/app/cli/iteration_reads.py"]
    n2["backend/tests/test_iteration_coordinator.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_reads.md"
    click n2 "../modules/test_iteration_coordinator.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Inbound | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PassAnswers](../entities/PassAnswers.md) | 36 | — | The successful replies that one selection pass hands from task to task. |
| [ReadTally](../entities/ReadTally.md) | 117 | — | Counts and durations of one poll's reads. It keeps no path, identifier, header, body or error text. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_apart_from_contact` | `(reply)` | — | What a reply says apart from contact times, in a form that can be compared. |
| `capacity_identity` | `(binding)` | — | The request path names the actor. This says which of its models an answer is for. |
| `read_name` | `(path, body)` | — | The fixed name of a read, or None for a write. The routing preview is a query that is sent with POST. |
