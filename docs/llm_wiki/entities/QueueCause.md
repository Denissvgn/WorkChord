# _QueueCause

**Location:** `backend/app/cli/iteration_coordinator.py:381`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_QueueCause` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `task` | `int` | *required* | — |
| `version` | `int` | *required* | — |
| `role` | `str` | *required* | — |
| `actor` | `int` | *required* | — |
| `profile` | `int` | *required* | — |
| `team_keys` | `tuple[str \| None, str \| None]` | *required* | — |
| `topology` | `tuple[str, int]` | *required* | — |
| `required` | `frozenset[str]` | *required* | — |
| `missing` | `tuple[str, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_QueueCause (backend/app/cli/iteration_coordinator.py)"]
    n1["_PollEvidence.record_queue_cause (backend/app/cli/iteration_coordinator.py)"]
    n1 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 0 | `actor`, `missing`, `profile`, `required`, `role`, `task`, `team_keys`, `topology`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_PollEvidence.record_queue_cause` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
