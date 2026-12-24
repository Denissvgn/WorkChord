# FakeGitHub

**Location:** `backend/tests/test_github_reconciliation.py:43`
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
    n1["test_retargeted_pull_uses_its_own_observations (backend/tests/database/test_github_closure_concurrency.py)"]
    n2["backend/tests/test_delivery_evidence.py"]
    n3["backend/tests/test_delivery_merge_gate.py"]
    n4["backend/tests/test_delivery_prerequisite_tools.py"]
    n5["github (backend/tests/test_github_reconciliation.py)"]
    n6["backend/tests/test_iteration_coordinator.py"]
    n7["backend/tests/test_release_review_verdicts.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/test_github_reconciliation.md"
    click n1 "../modules/test_github_closure_concurrency.md"
    click n2 "../modules/test_delivery_evidence.md"
    click n3 "../modules/test_delivery_merge_gate.md"
    click n4 "../modules/test_delivery_prerequisite_tools.md"
    click n5 "../modules/test_github_reconciliation.md"
    click n6 "../modules/test_iteration_coordinator.md"
    click n7 "../modules/test_release_review_verdicts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_github_reconciliation](../modules/test_github_reconciliation.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_retargeted_pull_uses_its_own_observations` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_delivery_evidence` | import | [test_delivery_evidence](../modules/test_delivery_evidence.md) | — |
| `test_delivery_merge_gate` | import | [test_delivery_merge_gate](../modules/test_delivery_merge_gate.md) | — |
| `test_delivery_prerequisite_tools` | import | [test_delivery_prerequisite_tools](../modules/test_delivery_prerequisite_tools.md) | — |
| `github` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |
| `test_iteration_coordinator` | import | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | — |
| `test_release_review_verdicts` | import | [test_release_review_verdicts](../modules/test_release_review_verdicts.md) | — |
