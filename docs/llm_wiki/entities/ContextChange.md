# _ContextChange

**Location:** `backend/app/services/live_attempt.py:42`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [live_attempt](../modules/live_attempt.md)

## Description

_Auto-generated from `_ContextChange` in `backend/app/services/live_attempt.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `version` | `int` | *required* | — |
| `links` | `frozenset[int]` | *required* | — |
| `applied` | `frozenset[int]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_ContextChange (backend/app/services/live_attempt.py)"]
    n1["NamedTuple"]
    n2["_context_change (backend/app/services/live_attempt.py)"]
    n3["_context_changes (backend/app/services/live_attempt.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/live_attempt.md"
    click n2 "../modules/live_attempt.md"
    click n3 "../modules/live_attempt.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [live_attempt](../modules/live_attempt.md) | 0 | `applied`, `links`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NamedTuple` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_context_change` | call | [live_attempt](../modules/live_attempt.md) | 1 |
| `_context_change` | type_reference | [live_attempt](../modules/live_attempt.md) | — |
| `_context_changes` | type_reference | [live_attempt](../modules/live_attempt.md) | — |
