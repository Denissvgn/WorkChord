# Attempt

**Location:** `backend/tests/test_live_attempt_updates.py:62`
**Kind:** Class
**Bases:** —
**Module:** [test_live_attempt_updates](../modules/test_live_attempt_updates.md)

## Description

One attempt in a managed project with strict review, and the ways its task can change.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(scope, call, factory)` | — | — |
| `server` | *(async)* `()` | `@asynccontextmanager` | One committed server command, with the authority of a workspace operator. |
| `body` | `(**values)` | — | — |
| `submission` | `(head, **values)` | — | — |
| `renew` | *(async)* `(key = 'renew', error = None, **values)` | — | — |
| `submit` | *(async)* `(head, key = 'submit-rework', error = None, **values)` | — | — |
| `work` | *(async)* `()` | — | — |
| `begin` | *(async)* `(key)` | — | — |
| `reject` | *(async)* `()` | — | Submit the first head, which links the pull request, and begin the rework of its rejection. |
| `pull` | `(head, **values)` | — | — |
| `deliver` | *(async)* `(pull, action = 'synchronize')` | — | — |
| `recorded_changes` | *(async)* `(delivery_id)` | — | How often one GitHub delivery changed the task. |
| `saved` | *(async)* `(key)` | — | The brief's goal, the assignment's state and how many receipts the command key has. |
| `update` | *(async)* `(head, action = 'synchronize', **values)` | — | GitHub reports the linked pull request; WorkChord records it. |
| `refresh` | *(async)* `(*links, fake)` | — | What a manual refresh or a catch-up does: the server itself reads GitHub. |
| `link` | *(async)* `(number = 39)` | — | — |
| `pull_link` | *(async)* `()` | — | — |
| `pull_links` | *(async)* `()` | — | — |
| `last_change` | *(async)* `(replace = None)` | — | — |
| `catch_up` | *(async)* `(key)` | — | — |
| `state` | *(async)* `()` | — | — |
| `refused` | *(async)* `(error = SCOPE_CHANGED)` | — | Every worker command is refused and nothing changes. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Attempt (backend/tests/test_live_attempt_updates.py)"]
    n1["started (backend/tests/test_live_attempt_updates.py)"]
    n1 --> n0
    click n0 "../modules/test_live_attempt_updates.md"
    click n1 "../modules/test_live_attempt_updates.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 22 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `started` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
