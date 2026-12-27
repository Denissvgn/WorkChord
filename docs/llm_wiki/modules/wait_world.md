# wait_world Module

**Path:** `backend/tests/support/wait_world.py`

## Description

One simulated host for ``wait``: a clock that only sleeping moves, scripted services, and a record of every read.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_watch` |
| `app.cli.iteration_profiles` | `ProfileError` |
| `app.cli.iteration_throttle` | `ReadThrottle` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_profiles.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_throttle.py"]
    n3["backend/app/cli/iteration_watch.py"]
    n4["backend/tests/support/wait_world.py"]
    n5["backend/tests/test_iteration_wake.py"]
    n6["backend/tests/test_iteration_wake_decisions.py"]
    n7["backend/tests/test_iteration_wake_server.py"]
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n0
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n6 --> n4
    n7 --> n4
    click n0 "../modules/iteration_profiles.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_throttle.md"
    click n3 "../modules/iteration_watch.md"
    click n4 "../modules/wait_world.md"
    click n5 "../modules/test_iteration_wake.md"
    click n6 "../modules/test_iteration_wake_decisions.md"
    click n7 "../modules/test_iteration_wake_server.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_wake](../modules/test_iteration_wake.md) |
| Inbound | [test_iteration_wake_decisions](../modules/test_iteration_wake_decisions.md) |
| Inbound | [test_iteration_wake_server](../modules/test_iteration_wake_server.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |
| Outbound | [iteration_watch](../modules/iteration_watch.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Killed](../entities/wait_world_Killed.md) | 21 | `BaseException` | The process ends here. No handler of the command may catch it. |
| [World](../entities/wait_world_World.md) | 48 | — | Tasks, pull requests and quotas by watch name. ``fail`` maps a watch name to what a read raises at a second. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `refused` | `(at)` | — | — |
| `unreachable` | `(at)` | — | — |
| `gh_refused` | `(at)` | — | — |
| `task` | `(task_id, status = 'planned', **changes)` | — | — |
| `quota` | `(actor, state = 'current', reason = 'newer_reading_unknown', action = 'none', **changes)` | — | — |
| `changes` | `(result)` | — | The events of a result as {watch: fields after the change}. |
