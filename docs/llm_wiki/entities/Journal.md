# Journal

**Location:** `backend/app/cli/iteration_supervisor.py:155`
**Kind:** Class
**Bases:** —
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

## Description

_Auto-generated from `Journal` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(path: Path, record: dict, *, read_only = False)` | — | — |
| `observe_fulfillment` | `(operation, observation)` | — | — |
| `lease_deadline` | `(*, confirmed = False)` | — | — |
| `observe_task_version` | `(task_id, version)` | — | — |
| `require_live_version` | `(version)` | — | — |
| `observe_intervention` | `(exc)` | — | — |
| `save` | `()` | — | — |
| `operation` | `(name: str, intent: dict, *, key: str \| None = None) -> dict` | — | — |
| `interrupted` | `()` | — | — |
| `check_dispatch` | `(name, operation, *, after_restart = False)` | — | — |
| `dispatch` | `(name, operation: dict, action, *, blocker = None, check_fence = None)` | — | — |
| `receipt` | `(name: str, operation: dict, evidence: dict)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Journal (backend/app/cli/iteration_supervisor.py)"]
    n1["_live_step (backend/app/cli/iteration_supervisor.py)"]
    n2["coordinate_delivery (backend/app/cli/iteration_supervisor.py)"]
    n3["execute (backend/app/cli/iteration_supervisor.py)"]
    n4["record_acceptance (backend/app/cli/iteration_supervisor.py)"]
    n5["status (backend/app/cli/iteration_supervisor.py)"]
    n6["attach (backend/tests/test_iteration_journal_texts.py)"]
    n7["test_failed_attachment_is_saved_without_the_checkout (backend/tests/test_iteration_journal_texts.py)"]
    n8["live_action (backend/tests/test_iteration_review.py)"]
    n9["test_accepted_candidate_takes_no_merge_authorization_and_only_its_own_merge (backend/tests/test_iteration_review.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n1 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
    click n3 "../modules/iteration_supervisor.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/test_iteration_journal_texts.md"
    click n7 "../modules/test_iteration_journal_texts.md"
    click n8 "../modules/test_iteration_review.md"
    click n9 "../modules/test_iteration_review.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 12 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_live_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `coordinate_delivery` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `execute` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 2 |
| `record_acceptance` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `status` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `attach` | call | [test_iteration_journal_texts](../modules/test_iteration_journal_texts.md) | 1 |
| `test_failed_attachment_is_saved_without_the_checkout` | call | [test_iteration_journal_texts](../modules/test_iteration_journal_texts.md) | 1 |
| `live_action` | call | [test_iteration_review](../modules/test_iteration_review.md) | 1 |
| `test_accepted_candidate_takes_no_merge_authorization_and_only_its_own_merge` | call | [test_iteration_review](../modules/test_iteration_review.md) | 1 |
