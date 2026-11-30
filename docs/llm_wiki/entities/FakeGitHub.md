# FakeGitHub

**Location:** `backend/tests/test_github_reconciliation.py:32`
**Kind:** Class
**Bases:** —
**Module:** [test_github_reconciliation](../modules/test_github_reconciliation.md)

## Description

A mutable pull request behind a mock transport; records every request.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `()` | — | — |
| `payload` | `(head, updated, *, number = 39, state = 'open', merged_at = None, draft = False)` | `@staticmethod` | — |
| `transport` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FakeGitHub (backend/tests/test_github_reconciliation.py)"]
    n1["backend/tests/test_delivery_prerequisite_tools.py"]
    n2["github (backend/tests/test_github_reconciliation.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_github_reconciliation.md"
    click n1 "../modules/test_delivery_prerequisite_tools.md"
    click n2 "../modules/test_github_reconciliation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_github_reconciliation](../modules/test_github_reconciliation.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_delivery_prerequisite_tools` | import | [test_delivery_prerequisite_tools](../modules/test_delivery_prerequisite_tools.md) | — |
| `github` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |
