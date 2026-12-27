# ReadThrottle

**Location:** `backend/app/cli/iteration_throttle.py:12`
**Kind:** Class
**Bases:** `ProfileError`
**Module:** [iteration_throttle](../modules/iteration_throttle.md)

## Description

Only delay data leaves the adapter. Never persist headers or response bodies.

``refused`` is False when the service named a time without refusing the rate, as with HTTP 503.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(until: float \| None = None, *, refused: bool = True)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReadThrottle (backend/app/cli/iteration_throttle.py)"]
    n1["ProfileError (backend/app/cli/iteration_profiles.py)"]
    n2["_get_json (backend/app/cli/iteration_profiles.py)"]
    n3["backend/app/cli/iteration_publish.py"]
    n4["cooldown (backend/app/cli/iteration_throttle.py)"]
    n5["github_throttle (backend/app/cli/iteration_throttle.py)"]
    n6["backend/app/cli/iteration_wait_state.py"]
    n7["refused (backend/tests/support/wait_world.py)"]
    n8["test_retry_headers_and_capped_probe_count (backend/tests/test_iteration_limits.py)"]
    n9["test_a_call_that_ends_when_the_cooldown_does_reads_new_watches_then (backend/tests/test_iteration_wake.py)"]
    n10["test_a_cooldown_that_ends_during_a_slow_read_is_followed_at_once (backend/tests/test_iteration_wake.py)"]
    n11["test_a_first_read_that_fails_holds_and_one_that_is_refused_is_counted (backend/tests/test_iteration_wake.py)"]
    n12["test_a_long_named_time_is_waited_out_by_the_whole_service (backend/tests/test_iteration_wake.py)"]
    n0 --> n1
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
    click n0 "../modules/iteration_throttle.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_profiles.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/iteration_throttle.md"
    click n5 "../modules/iteration_throttle.md"
    click n6 "../modules/iteration_wait_state.md"
    click n7 "../modules/wait_world.md"
    click n8 "../modules/test_iteration_limits.md"
    click n9 "../modules/test_iteration_wake.md"
    click n10 "../modules/test_iteration_wake.md"
    click n11 "../modules/test_iteration_wake.md"
    click n12 "../modules/test_iteration_wake.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_throttle](../modules/iteration_throttle.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ProfileError` | [iteration_profiles](../modules/iteration_profiles.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_get_json` | call | [iteration_profiles](../modules/iteration_profiles.md) | 1 |
| `iteration_publish` | import | [iteration_publish](../modules/iteration_publish.md) | — |
| `cooldown` | type_reference | [iteration_throttle](../modules/iteration_throttle.md) | — |
| `github_throttle` | call | [iteration_throttle](../modules/iteration_throttle.md) | 1 |
| `github_throttle` | type_reference | [iteration_throttle](../modules/iteration_throttle.md) | — |
| `iteration_wait_state` | import | [iteration_wait_state](../modules/iteration_wait_state.md) | — |
| `refused` | call | [wait_world](../modules/wait_world.md) | 1 |
| `test_retry_headers_and_capped_probe_count` | call | [test_iteration_limits](../modules/test_iteration_limits.md) | 1 |
| `test_a_call_that_ends_when_the_cooldown_does_reads_new_watches_then` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `test_a_cooldown_that_ends_during_a_slow_read_is_followed_at_once` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `test_a_first_read_that_fails_holds_and_one_that_is_refused_is_counted` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `test_a_long_named_time_is_waited_out_by_the_whole_service` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |

> References: showing 12 of 19 logical references; 7 omitted by the 12-row generated summary limit.
