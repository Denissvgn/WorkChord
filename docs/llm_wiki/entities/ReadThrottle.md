# ReadThrottle

**Location:** `backend/app/cli/iteration_throttle.py:12`
**Kind:** Class
**Bases:** `ProfileError`
**Module:** [iteration_throttle](../modules/iteration_throttle.md)

## Description

Only delay data leaves the adapter. Never persist headers or response bodies.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(until: float \| None = None)` | — | — |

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
    n6["backend/app/cli/iteration_watch.py"]
    n7["test_retry_headers_and_capped_probe_count (backend/tests/test_iteration_limits.py)"]
    n8["test_throttle_persists_only_for_the_affected_service (backend/tests/test_iteration_watch.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/iteration_throttle.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_profiles.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/iteration_throttle.md"
    click n5 "../modules/iteration_throttle.md"
    click n6 "../modules/iteration_watch.md"
    click n7 "../modules/test_iteration_limits.md"
    click n8 "../modules/test_iteration_watch.md"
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
| `iteration_watch` | import | [iteration_watch](../modules/iteration_watch.md) | — |
| `test_retry_headers_and_capped_probe_count` | call | [test_iteration_limits](../modules/test_iteration_limits.md) | 1 |
| `test_throttle_persists_only_for_the_affected_service` | call | [test_iteration_watch](../modules/test_iteration_watch.md) | 1 |
