# RowDispatchability

**Location:** `backend/app/services/agent_dispatchability.py:110`
**Kind:** Class
**Bases:** —
**Module:** [agent_dispatchability](../modules/agent_dispatchability.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One agent capacity row and whether its profile is dispatchable.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `team_member_id` | `int` | *required* | — |
| `row_name` | `str` | *required* | — |
| `profile_id` | `int` | *required* | — |
| `profile_name` | `str` | *required* | — |
| `profile` | `ProfileDispatchability` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `dispatchable` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RowDispatchability (backend/app/services/agent_dispatchability.py)"]
    n1["agent_row_dispatchability (backend/app/services/agent_dispatchability.py)"]
    n1 --> n0
    click n0 "../modules/agent_dispatchability.md"
    click n1 "../modules/agent_dispatchability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_dispatchability](../modules/agent_dispatchability.md) | 1 | `profile`, `profile_id`, `profile_name`, `row_name`, `team_member_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent_row_dispatchability` | call | [agent_dispatchability](../modules/agent_dispatchability.md) | 1 |
| `agent_row_dispatchability` | type_reference | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
