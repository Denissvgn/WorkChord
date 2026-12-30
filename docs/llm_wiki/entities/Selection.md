# _Selection

**Location:** `backend/app/cli/iteration_coordinator.py:1919`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Selection` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `command` | `dict` | *required* | — |
| `basis` | `tuple` | *required* | — |
| `runtimes` | `dict[str, tuple[datetime, _RoleContact \| None]]` | `field(compare=False, repr=False)` | — |
| `capacity_windows` | `dict[str, tuple[tuple[_Validity, ...], _RoleContact \| None]]` | `field(compare=False, repr=False)` | — |
| `preview` | `_Validity \| None` | `field(compare=False, repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `check_validity` | `(scope, now)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Selection (backend/app/cli/iteration_coordinator.py)"]
    n1["_candidate (backend/app/cli/iteration_coordinator.py)"]
    n1 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | `basis`, `capacity_windows`, `command`, `preview`, `runtimes` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_candidate` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
