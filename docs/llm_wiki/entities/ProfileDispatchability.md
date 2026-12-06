# ProfileDispatchability

**Location:** `backend/app/services/agent_dispatchability.py:89`
**Kind:** Class
**Bases:** —
**Module:** [agent_dispatchability](../modules/agent_dispatchability.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Whether work on one profile's rows can be dispatched, and to which actors.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `profile_id` | `int` | *required* | — |
| `actor_ids` | `tuple[int, ...]` | *required* | — |
| `reason` | `str \| None` | *required* | — |
| `model_bound_actor_ids` | `tuple[int, ...]` | `()` | — |
| `model_binding_required` | `bool` | `False` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `dispatchable` | `() -> bool` | `@property` | — |
| `has_enabled_model_binding` | `() -> bool` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProfileDispatchability (backend/app/services/agent_dispatchability.py)"]
    n1["profile_dispatchability (backend/app/services/agent_dispatchability.py)"]
    n1 --> n0
    click n0 "../modules/agent_dispatchability.md"
    click n1 "../modules/agent_dispatchability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_dispatchability](../modules/agent_dispatchability.md) | 2 | `actor_ids`, `model_binding_required`, `model_bound_actor_ids`, `profile_id`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `profile_dispatchability` | call | [agent_dispatchability](../modules/agent_dispatchability.md) | 1 |
| `profile_dispatchability` | type_reference | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
