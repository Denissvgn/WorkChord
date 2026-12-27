# Target

**Location:** `backend/tests/test_iteration_release_target.py:49`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_release_target](../modules/test_iteration_release_target.md)

## Description

A release cut and authorized for deployment, one host, and the target it deploys to.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root: Path, monkeypatch, *, ship_at = 'deployment', window = None, publish = False)` | — | — |
| `on` | `(installation, generation, hook = None)` | — | — |
| `save` | `(journal)` | — | — |
| `set` | `(**values)` | — | — |
| `state` | `()` | — | — |
| `fault` | `(**faults)` | — | — |
| `effects` | `()` | — | — |
| `decide` | `(stage, **extra)` | — | — |
| `run` | `(host = None, journal = None)` | — | — |
| `resume` | `()` | — | One release step of a coordinator pass, from the saved journal on. |
| `operation` | `(attempt = 1, journal = None)` | — | — |
| `kill` | `(name, *, before = False)` | — | End the coordinator around one hook: before it has an effect, or after it and before its result is saved. |
| `reopen` | `()` | — | — |
| `accept_again` | `()` | — | — |
| `holds_for_the_pm` | `()` | — | — |
| `window` | `(state)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Target (backend/tests/test_iteration_release_target.py)"]
    n1["Fleet.__init__ (backend/tests/test_iteration_delivery.py)"]
    n2["target (backend/tests/test_iteration_release_target.py)"]
    n3["test_canceled_release_stops_each_stage_before_its_effect (backend/tests/test_iteration_release_target.py)"]
    n4["test_every_effect_of_a_release_is_preceded_by_its_own_check_of_the_writer (backend/tests/test_iteration_release_target.py)"]
    n5["test_every_pass_waits_for_the_maintenance_window (backend/tests/test_iteration_release_target.py)"]
    n6["test_journal_holds_each_reading_and_decision_before_the_next_step (backend/tests/test_iteration_release_target.py)"]
    n7["test_lost_reply_of_a_provider_or_server_write_is_read_back (backend/tests/test_iteration_release_target.py)"]
    n8["test_merge_that_the_release_commit_holds_needs_no_new_cut (backend/tests/test_iteration_release_target.py)"]
    n9["test_merged_pull_request_that_was_not_observed_on_the_target_holds_for_the_pm (backend/tests/test_iteration_release_target.py)"]
    n10["test_path_in_the_repository_is_saved_whole (backend/tests/test_iteration_release_target.py)"]
    n11["test_provider_write_without_an_answer_is_read_back_and_not_repeated (backend/tests/test_iteration_release_target.py)"]
    n12["test_release_canceled_during_a_stage_stops_its_effect (backend/tests/test_iteration_release_target.py)"]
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
    click n0 "../modules/test_iteration_release_target.md"
    click n1 "../modules/test_iteration_delivery.md"
    click n2 "../modules/test_iteration_release_target.md"
    click n3 "../modules/test_iteration_release_target.md"
    click n4 "../modules/test_iteration_release_target.md"
    click n5 "../modules/test_iteration_release_target.md"
    click n6 "../modules/test_iteration_release_target.md"
    click n7 "../modules/test_iteration_release_target.md"
    click n8 "../modules/test_iteration_release_target.md"
    click n9 "../modules/test_iteration_release_target.md"
    click n10 "../modules/test_iteration_release_target.md"
    click n11 "../modules/test_iteration_release_target.md"
    click n12 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_release_target](../modules/test_iteration_release_target.md) | 16 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Fleet.__init__` | call | [test_iteration_delivery](../modules/test_iteration_delivery.md) | 1 |
| `target` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_canceled_release_stops_each_stage_before_its_effect` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_every_effect_of_a_release_is_preceded_by_its_own_check_of_the_writer` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_every_pass_waits_for_the_maintenance_window` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_journal_holds_each_reading_and_decision_before_the_next_step` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_lost_reply_of_a_provider_or_server_write_is_read_back` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_merge_that_the_release_commit_holds_needs_no_new_cut` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_merged_pull_request_that_was_not_observed_on_the_target_holds_for_the_pm` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_path_in_the_repository_is_saved_whole` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_provider_write_without_an_answer_is_read_back_and_not_repeated` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_release_canceled_during_a_stage_stops_its_effect` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |

> References: showing 12 of 21 logical references; 9 omitted by the 12-row generated summary limit.
