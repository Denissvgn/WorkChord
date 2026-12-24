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
    n7["test_a_failed_read_or_a_moved_pull_request_is_not_an_update (backend/tests/test_live_attempt_updates.py)"]
    n8["test_a_missing_head_is_read_and_the_same_attempt_goes_on (backend/tests/test_live_attempt_updates.py)"]
    n9["test_a_refresh_by_a_person_records_what_the_server_read (backend/tests/test_live_attempt_updates.py)"]
    n10["test_a_stale_read_in_a_refresh_changes_nothing (backend/tests/test_live_attempt_updates.py)"]
    n11["test_one_failed_read_in_a_refresh_stops_the_attempt (backend/tests/test_live_attempt_updates.py)"]
    n12["test_two_pull_requests_updated_in_one_read (backend/tests/test_live_attempt_updates.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/test_github_reconciliation.md"
    click n1 "../modules/test_github_closure_concurrency.md"
    click n2 "../modules/test_delivery_evidence.md"
    click n3 "../modules/test_delivery_merge_gate.md"
    click n4 "../modules/test_delivery_prerequisite_tools.md"
    click n5 "../modules/test_github_reconciliation.md"
    click n6 "../modules/test_iteration_coordinator.md"
    click n7 "../modules/test_live_attempt_updates.md"
    click n8 "../modules/test_live_attempt_updates.md"
    click n9 "../modules/test_live_attempt_updates.md"
    click n10 "../modules/test_live_attempt_updates.md"
    click n11 "../modules/test_live_attempt_updates.md"
    click n12 "../modules/test_live_attempt_updates.md"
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
| `test_a_failed_read_or_a_moved_pull_request_is_not_an_update` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
| `test_a_missing_head_is_read_and_the_same_attempt_goes_on` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
| `test_a_refresh_by_a_person_records_what_the_server_read` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
| `test_a_stale_read_in_a_refresh_changes_nothing` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
| `test_one_failed_read_in_a_refresh_stops_the_attempt` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
| `test_two_pull_requests_updated_in_one_read` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
