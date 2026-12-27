# ProfileError

**Location:** `backend/app/cli/iteration_profiles.py:26`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [iteration_profiles](../modules/iteration_profiles.md)

## Description

_Auto-generated from `ProfileError` in `backend/app/cli/iteration_profiles.py`._

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProfileError (backend/app/cli/iteration_profiles.py)"]
    n1["ValueError"]
    n2["ReadThrottle (backend/app/cli/iteration_throttle.py)"]
    n3["backend/app/cli/iteration_delivery.py"]
    n4["_get_json (backend/app/cli/iteration_profiles.py)"]
    n5["_git (backend/app/cli/iteration_profiles.py)"]
    n6["_read (backend/app/cli/iteration_profiles.py)"]
    n7["doctor (backend/app/cli/iteration_profiles.py)"]
    n8["backend/app/cli/iteration_throttle.py"]
    n9["backend/app/cli/iteration_watch.py"]
    n10["unreachable (backend/tests/support/wait_world.py)"]
    n11["backend/tests/test_iteration_profiles.py"]
    n12["test_a_quota_that_cannot_be_read_is_unavailable_and_no_change (backend/tests/test_iteration_wake.py)"]
    n13["test_an_unreadable_watch_is_not_a_change (backend/tests/test_iteration_watch.py)"]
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
    n13 --> n0
    click n0 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_throttle.md"
    click n3 "../modules/iteration_delivery.md"
    click n4 "../modules/iteration_profiles.md"
    click n5 "../modules/iteration_profiles.md"
    click n6 "../modules/iteration_profiles.md"
    click n7 "../modules/iteration_profiles.md"
    click n8 "../modules/iteration_throttle.md"
    click n9 "../modules/iteration_watch.md"
    click n10 "../modules/wait_world.md"
    click n11 "../modules/test_iteration_profiles.md"
    click n12 "../modules/test_iteration_wake.md"
    click n13 "../modules/test_iteration_watch.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_profiles](../modules/iteration_profiles.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |
| Subclass | `ReadThrottle` | [iteration_throttle](../modules/iteration_throttle.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_delivery` | import | [iteration_delivery](../modules/iteration_delivery.md) | — |
| `_get_json` | call | [iteration_profiles](../modules/iteration_profiles.md) | 4 |
| `_git` | call | [iteration_profiles](../modules/iteration_profiles.md) | 1 |
| `_read` | call | [iteration_profiles](../modules/iteration_profiles.md) | 2 |
| `doctor` | call | [iteration_profiles](../modules/iteration_profiles.md) | 1 |
| `iteration_throttle` | import | [iteration_throttle](../modules/iteration_throttle.md) | — |
| `iteration_watch` | import | [iteration_watch](../modules/iteration_watch.md) | — |
| `unreachable` | call | [wait_world](../modules/wait_world.md) | 1 |
| `test_iteration_profiles` | import | [test_iteration_profiles](../modules/test_iteration_profiles.md) | — |
| `test_a_quota_that_cannot_be_read_is_unavailable_and_no_change` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `test_an_unreadable_watch_is_not_a_change` | call | [test_iteration_watch](../modules/test_iteration_watch.md) | 2 |
