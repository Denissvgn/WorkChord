# iteration_throttle Module

**Path:** `backend/app/cli/iteration_throttle.py`

## Description

Bounded read backoff, scoped to one service in a watch journal.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_profiles` | `ProfileError` |
| `email.utils` | `parsedate_to_datetime` |
| `math` | `math` |
| `re` | `re` |
| `time` | `time` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_profiles.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_throttle.py"]
    n3["backend/app/cli/iteration_wait_state.py"]
    n4["backend/app/cli/iteration_watch.py"]
    n5["backend/tests/support/wait_world.py"]
    n6["backend/tests/test_iteration_limits.py"]
    n7["backend/tests/test_iteration_wake.py"]
    n8["backend/tests/test_iteration_watch.py"]
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n1 --> n4
    n2 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n4
    n6 --> n2
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n4
    click n0 "../modules/iteration_profiles.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_throttle.md"
    click n3 "../modules/iteration_wait_state.md"
    click n4 "../modules/iteration_watch.md"
    click n5 "../modules/wait_world.md"
    click n6 "../modules/test_iteration_limits.md"
    click n7 "../modules/test_iteration_wake.md"
    click n8 "../modules/test_iteration_watch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [iteration_wait_state](../modules/iteration_wait_state.md) |
| Inbound | [iteration_watch](../modules/iteration_watch.md) |
| Inbound | [wait_world](../modules/wait_world.md) |
| Inbound | [test_iteration_limits](../modules/test_iteration_limits.md) |
| Inbound | [test_iteration_wake](../modules/test_iteration_wake.md) |
| Inbound | [test_iteration_watch](../modules/test_iteration_watch.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ReadThrottle](../entities/ReadThrottle.md) | 12 | `ProfileError` | Only delay data leaves the adapter. Never persist headers or response bodies. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `retry_deadline` | `(headers, now: float) -> float \| None` | — | — |
| `github_throttle` | `(stderr: str) -> ReadThrottle \| None` | — | — |
| `cooldown` | `(previous: dict, error: ReadThrottle, now: float) -> dict` | — | — |
