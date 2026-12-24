# ReviewerFeasibility

**Location:** `backend/app/schemas/agent_routing.py:1028`
**Kind:** Pydantic model
**Bases:** `RoutingContractModel`
**Module:** [agent_routing](../modules/agent_routing.md)

## Description

Visible facts for the requested reviewer. No preview token or candidate approval.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `status` | `Literal['eligible', 'blocked', 'insufficient']` | `status` | Yes | No | — | — | — | — |
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `task_version` | `int` | `task_version` | Yes | No | — | — | — | — |
| `assessment_id` | `int \| None` | `assessment_id` | Yes | Yes | — | — | — | — |
| `executor_actor_id` | `int` | `executor_actor_id` | Yes | No | — | — | — | — |
| `executor_binding_id` | `int` | `executor_binding_id` | Yes | No | — | — | — | — |
| `reviewer_profile_id` | `int` | `reviewer_profile_id` | Yes | No | — | — | — | — |
| `reviewer_actor_id` | `int \| None` | `reviewer_actor_id` | Yes | Yes | — | — | — | — |
| `reviewer_binding_id` | `int` | `reviewer_binding_id` | Yes | No | — | — | — | — |
| `required_skill_levels` | `dict[str, int]` | `required_skill_levels` | Yes | No | — | — | — | — |
| `observed_skill_levels` | `dict[str, int]` | `observed_skill_levels` | Yes | No | — | — | — | — |
| `blocker_codes` | `list[str]` | `blocker_codes` | Yes | No | — | — | — | — |
| `responsible_role` | `Literal['pm', 'operator', 'reviewer']` | `responsible_role` | Yes | No | — | — | — | — |
| `next_step_code` | `Literal['verify', 'assessment', 'skills', 'independence', 'runtime', 'refresh']` | `next_step_code` | Yes | No | — | — | — | — |
| `next_step` | `str` | `next_step` | Yes | No | — | — | — | — |
| `revisions` | `dict[str, str]` | `revisions` | Yes | No | — | — | — | — |
| `different_publisher_required` | `bool` | `different_publisher_required` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReviewerFeasibility (backend/app/schemas/agent_routing.py)"]
    n1["RoutingContractModel (backend/app/schemas/agent_routing.py)"]
    n2["get_reviewer_feasibility (backend/app/routers/agent.py)"]
    n3["check_reviewer (backend/app/services/reviewer_feasibility.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/agent_routing.md"
    click n1 "../modules/agent_routing.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/reviewer_feasibility.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_routing](../modules/agent_routing.md) | 0 | `assessment_id`, `blocker_codes`, `different_publisher_required`, `executor_actor_id`, `executor_binding_id`, `next_step`, `next_step_code`, `observed_skill_levels`, `required_skill_levels`, `responsible_role`, `reviewer_actor_id`, `reviewer_binding_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RoutingContractModel` | [agent_routing](../modules/agent_routing.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_reviewer_feasibility` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `check_reviewer` | type_reference | [reviewer_feasibility](../modules/reviewer_feasibility.md) | — |
