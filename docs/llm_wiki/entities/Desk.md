# Desk

**Location:** `backend/tests/test_own_work_history.py:34`
**Kind:** Class
**Bases:** —
**Module:** [test_own_work_history](../modules/test_own_work_history.md)

## Description

One planned task, its owner, a second person and the agents that reach it over one transport.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(factory, scenario, transport, call, monkeypatch, owner, other)` | — | — |
| `new_task` | *(async)* `(*, backlog = False, **fields)` | — | A planned decision task that is ready for an agent as well; ``backlog`` leaves it out of the iteration. |
| `version` | *(async)* `(task_id)` | — | — |
| `add_agents` | *(async)* `()` | — | — |
| `agent` | *(async)* `(name, tool, path, body, *, method = 'POST', **arguments)` | — | — |
| `patch` | *(async)* `(task_id, status)` | — | — |
| `task_command` | *(async)* `(task_id, action, name = 'pm')` | — | — |
| `assign` | *(async)* `(task_id, name, purpose)` | — | — |
| `begin` | *(async)* `(task_id)` | — | — |
| `verdict` | *(async)* `(task_id, verdict)` | — | — |
| `set_status` | *(async)* `(person, task_id, status)` | — | — |
| `owner_command` | *(async)* `(task_id, *actions)` | — | — |
| `owner_finishes` | *(async)* `(task_id)` | — | The owner does whatever is left, so that they are the recorded executor of finished work. |
| `owner_is_refused` | *(async)* `(task_id, reason)` | — | — |
| `owner_accepts` | *(async)* `(task_id)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Desk (backend/tests/test_own_work_history.py)"]
    n1["desk (backend/tests/test_own_work_history.py)"]
    n1 --> n0
    click n0 "../modules/test_own_work_history.md"
    click n1 "../modules/test_own_work_history.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_own_work_history](../modules/test_own_work_history.md) | 15 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `desk` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |
