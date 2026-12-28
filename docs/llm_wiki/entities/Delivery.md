# Delivery

**Location:** `backend/tests/support/advisory.py:153`
**Kind:** Class
**Bases:** —
**Module:** [advisory](../modules/advisory.md)

## Description

One candidate with its operator files; ``cli`` runs the command as one of the four processes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(tmp, monkeypatch)` | — | — |
| `_mock` | `(request)` | — | — |
| `plan` | `(**changes)` | — | — |
| `request_arguments` | `(**plan)` | — | — |
| `target_arguments` | `()` | — | — |
| `answer_arguments` | `(name = 'first', *, findings = (), session = None, harness = 'claude-code', packet = None, root = None, observed_model = 'reviewer@high', **assessment)` | — | — |
| `accept_arguments` | `(name = 'first')` | — | — |
| `proceed_arguments` | `(reason = 'No reviewer is free this week')` | — | — |
| `environment` | `(key, origin)` | `@staticmethod` | — |
| `cli` | `(arguments, key = ADMIN)` | — | — |
| `expect` | `(code, arguments, key = ADMIN)` | — | — |
| `ask` | `(code = 0, **plan)` | — | — |
| `reply` | `(name = 'first', key = REVIEWER, code = 0, **answer)` | — | — |
| `accept` | `(name = 'first', code = 0)` | — | — |
| `note` | `(key = WORKER, code = 0)` | — | — |
| `gate` | `(code = 0)` | — | — |
| `record` | `()` | — | — |
| `correct` | `()` | — | A new candidate commit on the same base, also when the same head is corrected twice within one second. |
| `return_to` | `(head)` | — | An exact earlier candidate on the same base. |
| `processes` | `(tmp)` | `@contextmanager` | Serve the stand-in on a loopback port and yield a function that starts the installed command. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Delivery (backend/tests/support/advisory.py)"]
    n1["delivery (backend/tests/test_iteration_advisory.py)"]
    n2["live (backend/tests/test_iteration_advisory_server.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/advisory.md"
    click n1 "../modules/test_iteration_advisory.md"
    click n2 "../modules/test_iteration_advisory_server.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [advisory](../modules/advisory.md) | 20 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `delivery` | call | [test_iteration_advisory](../modules/test_iteration_advisory.md) | 1 |
| `live` | call | [test_iteration_advisory_server](../modules/test_iteration_advisory_server.md) | 1 |
