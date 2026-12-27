# Fleet

**Location:** `backend/tests/test_iteration_delivery.py:181`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_delivery](../modules/test_iteration_delivery.md)

## Description

_Auto-generated from `Fleet` in `backend/tests/test_iteration_delivery.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root, monkeypatch, capsys)` | — | — |
| `run_state` | `(status, *, session = 'gone-session')` | — | — |
| `task_state` | `(status, *, displayed = None, accepted = False)` | — | — |
| `accept_another_attempt` | `()` | — | A second attempt merges its own pull request, and the task is accepted again. |
| `another_task` | `(task_id)` | — | One more task that is merged into the release target and accepted. |
| `another_release` | `(tasks, release = 11, version = '1.3.0', closeout = ())` | — | — |
| `authorize_deployment` | `(machine)` | — | — |
| `authorize_deployment_at` | `(machine, commit)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Fleet (backend/tests/test_iteration_delivery.py)"]
    n1["fleet (backend/tests/test_iteration_delivery.py)"]
    n1 --> n0
    click n0 "../modules/test_iteration_delivery.md"
    click n1 "../modules/test_iteration_delivery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_delivery](../modules/test_iteration_delivery.md) | 8 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `fleet` | call | [test_iteration_delivery](../modules/test_iteration_delivery.md) | 1 |
