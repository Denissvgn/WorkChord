# AgentRoutingRolloutMode

**Location:** `backend/app/services/agent_routing_rollout.py:22`
**Kind:** Enum
**Bases:** `StrEnum`
**Module:** [agent_routing_rollout](../modules/agent_routing_rollout.md)

## Description

Deployment-owned model-aware routing rollout modes.

## Attributes

| Name | Declared value | Description |
|------|-------|-------------|
| `OFF` | `'off'` | — |
| `SHADOW` | `'shadow'` | — |
| `ENFORCED` | `'enforced'` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRoutingRolloutMode (backend/app/services/agent_routing_rollout.py)"]
    n1["StrEnum"]
    n2["backend/app/cli/iteration_coordinator.py"]
    n3["AgentRoutingRolloutService.status (backend/app/services/agent_routing_rollout.py)"]
    n4["backend/app/services/agent_routing_service.py"]
    n5["backend/app/services/agent_work_service.py"]
    n6["backend/app/services/reviewer_feasibility.py"]
    n7["backend/tests/test_agent_routing_rollout.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/agent_routing_rollout.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/agent_routing_rollout.md"
    click n4 "../modules/agent_routing_service.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/reviewer_feasibility.md"
    click n7 "../modules/test_agent_routing_rollout.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_routing_rollout](../modules/agent_routing_rollout.md) | 0 | `ENFORCED`, `OFF`, `SHADOW` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `StrEnum` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration_coordinator` | import | [iteration_coordinator](../modules/iteration_coordinator.md) | — |
| `AgentRoutingRolloutService.status` | call | [agent_routing_rollout](../modules/agent_routing_rollout.md) | 1 |
| `agent_routing_service` | import | [agent_routing_service](../modules/agent_routing_service.md) | — |
| `agent_work_service` | import | [agent_work_service](../modules/agent_work_service.md) | — |
| `reviewer_feasibility` | import | [reviewer_feasibility](../modules/reviewer_feasibility.md) | — |
| `test_agent_routing_rollout` | import | [test_agent_routing_rollout](../modules/test_agent_routing_rollout.md) | — |
