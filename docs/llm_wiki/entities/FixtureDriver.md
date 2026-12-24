# FixtureDriver

**Location:** `backend/tests/test_iteration_supervisor.py:103`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_supervisor](../modules/test_iteration_supervisor.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `FixtureDriver` in `backend/tests/test_iteration_supervisor.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `provider` | `DisposableProvider` | *required* | — |
| `client` | `httpx.AsyncClient` | *required* | — |
| `worker_key` | `str` | *required* | — |
| `coordinator_key` | `str` | *required* | — |
| `requests` | `Counter` | *required* | — |
| `writes` | `list` | *required* | — |
| `start_process` | `type[PreloadedCli] \| type[InterpreterCli]` | `PreloadedCli` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `cli` | *(async)* `(argv, *, kill_after = None, kill_before = None, kill_before_occurrence = 1, fail_before = None, timeout_before = None, read_delays = None, now = NOW, github_adapter = False, denied_submit = False, intent_delay = None, before_work_decision = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FixtureDriver (backend/tests/test_iteration_supervisor.py)"]
    n1["runner (backend/tests/test_iteration_supervisor.py)"]
    n1 --> n0
    click n0 "../modules/test_iteration_supervisor.md"
    click n1 "../modules/test_iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | 1 | `client`, `coordinator_key`, `provider`, `requests`, `start_process`, `worker_key`, `writes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `runner` | call | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | 1 |
