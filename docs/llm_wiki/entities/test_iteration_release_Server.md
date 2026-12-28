# Server

**Location:** `backend/tests/test_iteration_release.py:35`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_release](../modules/test_iteration_release.md)

## Description

WorkChord's operator reads and release update, with request validation.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `()` | — | — |
| `record_deployment` | `(request, project_id, release_id)` | — | The release deployments contract: identity is environment, revision and time; replays return the event. |
| `handler` | `(request)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Server (backend/tests/test_iteration_release.py)"]
    n1["World.__init__ (backend/tests/test_iteration_release.py)"]
    n2["backend/tests/test_iteration_release_target.py"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_iteration_release.md"
    click n1 "../modules/test_iteration_release.md"
    click n2 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_release](../modules/test_iteration_release.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `World.__init__` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
| `test_iteration_release_target` | import | [test_iteration_release_target](../modules/test_iteration_release_target.md) | — |
