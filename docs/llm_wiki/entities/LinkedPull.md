# _LinkedPull

**Location:** `backend/app/services/live_attempt.py:185`
**Kind:** Class
**Bases:** `NamedTuple`
**Module:** [live_attempt](../modules/live_attempt.md)

## Description

_Auto-generated from `_LinkedPull` in `backend/app/services/live_attempt.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `heads` | `frozenset[Optional[str]]` | *required* | — |
| `open` | `bool` | *required* | — |
| `updated` | `bool` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_LinkedPull (backend/app/services/live_attempt.py)"]
    n1["NamedTuple"]
    n2["_delivers_current_head (backend/app/services/live_attempt.py)"]
    n3["_linked_pulls (backend/app/services/live_attempt.py)"]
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
| [live_attempt](../modules/live_attempt.md) | 0 | `heads`, `open`, `updated` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NamedTuple` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_delivers_current_head` | type_reference | [live_attempt](../modules/live_attempt.md) | — |
| `_linked_pulls` | call | [live_attempt](../modules/live_attempt.md) | 2 |
| `_linked_pulls` | type_reference | [live_attempt](../modules/live_attempt.md) | — |
