# Person

**Location:** `backend/tests/test_owner_accepts_own_work.py:35`
**Kind:** Class
**Bases:** —
**Module:** [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md)

## Description

A signed-in person working on tasks through the public routes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(http)` | — | — |
| `task` | *(async)* `(task_id)` | — | — |
| `command` | *(async)* `(task_id, action, reason = 'Next step')` | — | — |
| `progress` | *(async)* `(task_id, **changes)` | — | Save the evidence of every criterion; ``changes`` replaces single evidence texts by criterion. |
| `do_by_hand` | *(async)* `(task_id)` | — | — |
| `write` | *(async)* `(task_id, path, *, headers = None, **changes)` | — | — |
| `accept_as_owner` | *(async)* `(task_id, **changes)` | — | — |
| `review` | *(async)* `(task_id, verdict = 'accept', **changes)` | — | — |
| `actions` | *(async)* `(task_id)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Person (backend/tests/test_owner_accepts_own_work.py)"]
    n1["a_local_browser_starts (backend/tests/test_own_work_history.py)"]
    n2["desk (backend/tests/test_own_work_history.py)"]
    n3["the_shared_admin_key_finishes (backend/tests/test_own_work_history.py)"]
    n4["the_shared_admin_key_starts (backend/tests/test_own_work_history.py)"]
    n5["the_shared_admin_key_writes_the_evidence (backend/tests/test_own_work_history.py)"]
    n6["test_a_summary_is_never_accepted_as_own_work (backend/tests/test_owner_accepts_own_work.py)"]
    n7["test_a_trusted_local_browser_without_a_signed_in_person_cannot_use_it (backend/tests/test_owner_accepts_own_work.py)"]
    n8["test_an_agent_that_only_planned_the_decisions_does_not_stand_in_the_owners_way (backend/tests/test_owner_accepts_own_work.py)"]
    n9["test_an_offered_assignment_that_never_began_and_a_review_assignment_are_not_agent_work (backend/tests/test_owner_accepts_own_work.py)"]
    n10["test_an_owner_closes_their_own_decision_task_and_it_never_reads_as_a_review (backend/tests/test_owner_accepts_own_work.py)"]
    n11["test_an_unfinished_prerequisite_and_a_pending_merge_still_hold_own_work (backend/tests/test_owner_accepts_own_work.py)"]
    n12["test_blocked_and_canceled_own_work_names_the_step_that_leads_to_acceptance (backend/tests/test_owner_accepts_own_work.py)"]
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
    click n0 "../modules/test_owner_accepts_own_work.md"
    click n1 "../modules/test_own_work_history.md"
    click n2 "../modules/test_own_work_history.md"
    click n3 "../modules/test_own_work_history.md"
    click n4 "../modules/test_own_work_history.md"
    click n5 "../modules/test_own_work_history.md"
    click n6 "../modules/test_owner_accepts_own_work.md"
    click n7 "../modules/test_owner_accepts_own_work.md"
    click n8 "../modules/test_owner_accepts_own_work.md"
    click n9 "../modules/test_owner_accepts_own_work.md"
    click n10 "../modules/test_owner_accepts_own_work.md"
    click n11 "../modules/test_owner_accepts_own_work.md"
    click n12 "../modules/test_owner_accepts_own_work.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `a_local_browser_starts` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |
| `desk` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |
| `the_shared_admin_key_finishes` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |
| `the_shared_admin_key_starts` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |
| `the_shared_admin_key_writes_the_evidence` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |
| `test_a_summary_is_never_accepted_as_own_work` | call | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 1 |
| `test_a_trusted_local_browser_without_a_signed_in_person_cannot_use_it` | call | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 1 |
| `test_an_agent_that_only_planned_the_decisions_does_not_stand_in_the_owners_way` | call | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 1 |
| `test_an_offered_assignment_that_never_began_and_a_review_assignment_are_not_agent_work` | call | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 1 |
| `test_an_owner_closes_their_own_decision_task_and_it_never_reads_as_a_review` | call | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 1 |
| `test_an_unfinished_prerequisite_and_a_pending_merge_still_hold_own_work` | call | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 1 |
| `test_blocked_and_canceled_own_work_names_the_step_that_leads_to_acceptance` | call | [test_owner_accepts_own_work](../modules/test_owner_accepts_own_work.md) | 1 |

> References: showing 12 of 22 logical references; 10 omitted by the 12-row generated summary limit.
