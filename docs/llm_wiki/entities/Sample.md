# Sample

**Location:** `backend/app/cli/iteration_limits.py:71`
**Kind:** Class
**Bases:** —
**Module:** [iteration_limits](../modules/iteration_limits.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Sample` in `backend/app/cli/iteration_limits.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `observed` | `datetime` | *required* | — |
| `windows` | `dict[str, tuple[int \| str, datetime]]` | *required* | — |
| `short_stop` | `datetime \| None` | *required* | — |
| `harness` | `str` | `'codex'` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `payload` | `() -> dict` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Sample (backend/app/cli/iteration_limits.py)"]
    n1["_check_order (backend/app/cli/iteration_limits.py)"]
    n2["_matches (backend/app/cli/iteration_limits.py)"]
    n3["compare (backend/app/cli/iteration_limits.py)"]
    n4["sample (backend/app/cli/iteration_limits.py)"]
    n5["normalize (backend/app/cli/subscription_sources.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/iteration_limits.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/iteration_limits.md"
    click n3 "../modules/iteration_limits.md"
    click n4 "../modules/iteration_limits.md"
    click n5 "../modules/subscription_sources.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_limits](../modules/iteration_limits.md) | 1 | `harness`, `observed`, `short_stop`, `windows` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_order` | type_reference | [iteration_limits](../modules/iteration_limits.md) | — |
| `_matches` | type_reference | [iteration_limits](../modules/iteration_limits.md) | — |
| `compare` | call | [iteration_limits](../modules/iteration_limits.md) | 1 |
| `compare` | type_reference | [iteration_limits](../modules/iteration_limits.md) | — |
| `sample` | call | [iteration_limits](../modules/iteration_limits.md) | 1 |
| `sample` | type_reference | [iteration_limits](../modules/iteration_limits.md) | — |
| `normalize` | call | [subscription_sources](../modules/subscription_sources.md) | 1 |
