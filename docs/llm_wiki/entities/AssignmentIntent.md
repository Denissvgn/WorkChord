# AssignmentIntent

**Location:** `backend/app/services/agent_routing_policy.py:193`
**Kind:** Enum
**Bases:** `StrEnum`
**Module:** [agent_routing_policy](../modules/agent_routing_policy.md)

## Description

Normalized assignment intents derived from purpose and queue class.

## Attributes

| Name | Declared value | Description |
|------|-------|-------------|
| `EXECUTION` | `'execution'` | — |
| `VERIFICATION` | `'verification'` | — |
| `REWORK` | `'rework'` | — |
| `RECOVERY` | `'recovery'` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AssignmentIntent (backend/app/services/agent_routing_policy.py)"]
    n1["StrEnum"]
    n2["backend/app/services/agent_dispatchability.py"]
    n3["evaluate_actor_authorization (backend/app/services/agent_routing_policy.py)"]
    n4["evaluate_assignment_compatibility (backend/app/services/agent_routing_policy.py)"]
    n5["required_assignment_mode (backend/app/services/agent_routing_policy.py)"]
    n6["test_execution_intents_share_capacity_profile_rules (backend/tests/test_agent_routing_contract.py)"]
    n7["test_role_profile_modes_cover_every_intent_the_role_receives (backend/tests/test_agent_routing_contract.py)"]
    n8["backend/tests/test_pm_agent_execution_refusal.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/agent_routing_policy.md"
    click n2 "../modules/agent_dispatchability.md"
    click n3 "../modules/agent_routing_policy.md"
    click n4 "../modules/agent_routing_policy.md"
    click n5 "../modules/agent_routing_policy.md"
    click n6 "../modules/test_agent_routing_contract.md"
    click n7 "../modules/test_agent_routing_contract.md"
    click n8 "../modules/test_pm_agent_execution_refusal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_routing_policy](../modules/agent_routing_policy.md) | 0 | `EXECUTION`, `RECOVERY`, `REWORK`, `VERIFICATION` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrEnum` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent_dispatchability` | import | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
| `evaluate_actor_authorization` | call | [agent_routing_policy](../modules/agent_routing_policy.md) | 1 |
| `evaluate_assignment_compatibility` | call | [agent_routing_policy](../modules/agent_routing_policy.md) | 1 |
| `required_assignment_mode` | call | [agent_routing_policy](../modules/agent_routing_policy.md) | 1 |
| `test_execution_intents_share_capacity_profile_rules` | type_reference | [test_agent_routing_contract](../modules/test_agent_routing_contract.md) | — |
| `test_role_profile_modes_cover_every_intent_the_role_receives` | type_reference | [test_agent_routing_contract](../modules/test_agent_routing_contract.md) | — |
| `test_pm_agent_execution_refusal` | import | [test_pm_agent_execution_refusal](../modules/test_pm_agent_execution_refusal.md) | — |
