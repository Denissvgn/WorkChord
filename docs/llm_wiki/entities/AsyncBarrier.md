# AsyncBarrier

**Location:** `backend/tests/support/faults.py:45`
**Kind:** Class
**Bases:** —
**Module:** [faults](../modules/faults.md)

## Description

Reusable asyncio barrier for controlled concurrency interleavings.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(participants: int) -> None` | — | — |
| `wait` | *(async)* `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AsyncBarrier (backend/tests/support/faults.py)"]
    n1["test_a_catch_up_racing_the_closure_webhook_records_the_closure_once (backend/tests/database/test_github_closure_concurrency.py)"]
    n2["test_batch_catch_up_racing_second_link_webhook_resolves_once (backend/tests/database/test_github_closure_concurrency.py)"]
    n3["test_shared_pull_merge_evaluates_each_tasks_own_project (backend/tests/database/test_github_closure_concurrency.py)"]
    n4["test_shared_pull_merge_races_catch_up_and_duplicate_delivery (backend/tests/database/test_github_closure_concurrency.py)"]
    n5["test_shared_pull_merge_redelivery_skips_all_recorded_links (backend/tests/database/test_github_closure_concurrency.py)"]
    n6["test_shared_pull_merge_retry_recovers_link_missing_from_legacy_receipt (backend/tests/database/test_github_closure_concurrency.py)"]
    n7["test_shared_pull_merge_rolls_back_all_links_and_can_retry (backend/tests/database/test_github_closure_concurrency.py)"]
    n8["test_two_racing_catch_ups_record_the_closure_once (backend/tests/database/test_github_closure_concurrency.py)"]
    n9["test_postgresql_race_matrix_preserves_all_invariants (backend/tests/database/test_postgresql_concurrency.py)"]
    n10["backend/tests/support/__init__.py"]
    n11["test_async_barrier_controls_interleaving (backend/tests/test_database_harness.py)"]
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
    click n0 "../modules/faults.md"
    click n1 "../modules/test_github_closure_concurrency.md"
    click n2 "../modules/test_github_closure_concurrency.md"
    click n3 "../modules/test_github_closure_concurrency.md"
    click n4 "../modules/test_github_closure_concurrency.md"
    click n5 "../modules/test_github_closure_concurrency.md"
    click n6 "../modules/test_github_closure_concurrency.md"
    click n7 "../modules/test_github_closure_concurrency.md"
    click n8 "../modules/test_github_closure_concurrency.md"
    click n9 "../modules/test_postgresql_concurrency.md"
    click n10 "../modules/support___init__.md"
    click n11 "../modules/test_database_harness.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [faults](../modules/faults.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_a_catch_up_racing_the_closure_webhook_records_the_closure_once` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 2 |
| `test_batch_catch_up_racing_second_link_webhook_resolves_once` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_shared_pull_merge_evaluates_each_tasks_own_project` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_shared_pull_merge_races_catch_up_and_duplicate_delivery` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_shared_pull_merge_redelivery_skips_all_recorded_links` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 2 |
| `test_shared_pull_merge_retry_recovers_link_missing_from_legacy_receipt` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 3 |
| `test_shared_pull_merge_rolls_back_all_links_and_can_retry` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 2 |
| `test_two_racing_catch_ups_record_the_closure_once` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_postgresql_race_matrix_preserves_all_invariants` | call | [test_postgresql_concurrency](../modules/test_postgresql_concurrency.md) | 8 |
| `__init__` | import | [support___init__](../modules/support___init__.md) | — |
| `test_async_barrier_controls_interleaving` | call | [test_database_harness](../modules/test_database_harness.md) | 1 |
