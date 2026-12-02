# LiveStatus

**Location:** `backend/app/cli/iteration_supervisor.py:1248`
**Kind:** Class
**Bases:** —
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `LiveStatus` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `step` | `NextStep` | *required* | — |
| `fence` | `dict` | *required* | — |
| `record` | `dict` | *required* | — |
| `available` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LiveStatus (backend/app/cli/iteration_supervisor.py)"]
    n1["_live_step (backend/app/cli/iteration_supervisor.py)"]
    n1 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n1 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 0 | `available`, `fence`, `record`, `step` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_live_step` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
