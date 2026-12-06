# DispatchTeam

**Location:** `backend/app/services/agent_dispatchability.py:78`
**Kind:** Class
**Bases:** —
**Module:** [agent_dispatchability](../modules/agent_dispatchability.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

The team whose PM would dispatch: a topology, or any team when ``topology_id`` is None.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `topology_id` | `int \| None` | `None` | — |
| `topology_key` | `str \| None` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DispatchTeam (backend/app/services/agent_dispatchability.py)"]
    n1["_actor_reason (backend/app/services/agent_dispatchability.py)"]
    n2["agent_row_dispatchability (backend/app/services/agent_dispatchability.py)"]
    n3["profile_dispatchability (backend/app/services/agent_dispatchability.py)"]
    n4["requesting_dispatch_team (backend/app/services/agent_dispatchability.py)"]
    n5["test_enforced_routing_requires_an_enabled_model_binding (backend/tests/test_agent_dispatchability.py)"]
    n6["test_the_shared_rule_names_the_dispatchable_actors_and_each_reason (backend/tests/test_agent_dispatchability.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/agent_dispatchability.md"
    click n1 "../modules/agent_dispatchability.md"
    click n2 "../modules/agent_dispatchability.md"
    click n3 "../modules/agent_dispatchability.md"
    click n4 "../modules/agent_dispatchability.md"
    click n5 "../modules/test_agent_dispatchability.md"
    click n6 "../modules/test_agent_dispatchability.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_dispatchability](../modules/agent_dispatchability.md) | 0 | `topology_id`, `topology_key` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_actor_reason` | type_reference | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
| `agent_row_dispatchability` | type_reference | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
| `profile_dispatchability` | type_reference | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
| `requesting_dispatch_team` | call | [agent_dispatchability](../modules/agent_dispatchability.md) | 1 |
| `requesting_dispatch_team` | type_reference | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
| `test_enforced_routing_requires_an_enabled_model_binding` | call | [test_agent_dispatchability](../modules/test_agent_dispatchability.md) | 1 |
| `test_the_shared_rule_names_the_dispatchable_actors_and_each_reason` | call | [test_agent_dispatchability](../modules/test_agent_dispatchability.md) | 1 |
