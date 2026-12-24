# ReviewerFeasibilityRequest

**Location:** `backend/app/schemas/agent_routing.py:1017`
**Kind:** Pydantic model
**Bases:** `RoutingContractModel`
**Module:** [agent_routing](../modules/agent_routing.md)

## Description

Proposed delivery identities, never a dispatch request.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_task_version` | `int` | `expected_task_version` | Yes | No | — | ge=1 | — | — |
| `executor_actor_id` | `int` | `executor_actor_id` | Yes | No | — | ge=1 | — | — |
| `executor_binding_id` | `int` | `executor_binding_id` | Yes | No | — | ge=1 | — | — |
| `reviewer_profile_id` | `int` | `reviewer_profile_id` | Yes | No | — | ge=1 | — | — |
| `reviewer_binding_id` | `int` | `reviewer_binding_id` | Yes | No | — | ge=1 | — | — |
| `assessment_id` | `int \| None` | `assessment_id` | No | Yes | `None` | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReviewerFeasibilityRequest (backend/app/schemas/agent_routing.py)"]
    n1["RoutingContractModel (backend/app/schemas/agent_routing.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["get_reviewer_feasibility (backend/app/routers/agent.py)"]
    n4["check_reviewer (backend/app/services/reviewer_feasibility.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/agent_routing.md"
    click n1 "../modules/agent_routing.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/reviewer_feasibility.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_routing](../modules/agent_routing.md) | 0 | `assessment_id`, `executor_actor_id`, `executor_binding_id`, `expected_task_version`, `reviewer_binding_id`, `reviewer_profile_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RoutingContractModel` | [agent_routing](../modules/agent_routing.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `get_reviewer_feasibility` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `check_reviewer` | type_reference | [reviewer_feasibility](../modules/reviewer_feasibility.md) | — |
