# AgentTaskPatch

**Location:** `backend/app/schemas/agent.py:303`
**Kind:** Pydantic model
**Bases:** `TaskUpdate`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Agent task patch request with optimistic concurrency.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_version` | `int` | `expected_version` | Yes | No | — | ge=1 | — | — |
| `claim_id` | `Optional[str]` | `claim_id` | No | Yes | `None` | max_length=64; min_length=16 | — | — |
| `claim_generation` | `Optional[int]` | `claim_generation` | No | Yes | `None` | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTaskPatch (backend/app/schemas/agent.py)"]
    n1["TaskUpdate (backend/app/schemas/task.py)"]
    n2["update_task (backend/app/mcp_agent_tools.py)"]
    n3["patch_agent_task (backend/app/routers/agent.py)"]
    n4["patch_planning_task (backend/app/routers/agent_planning.py)"]
    n5["AgentPlanningService.patch_task (backend/app/services/agent_planning_service.py)"]
    n6["AgentService.patch_task (backend/app/services/agent_service.py)"]
    n7["test_a_worker_and_a_pm_agent_start_on_an_accepted_prerequisite (backend/tests/test_start_on_accepted_prerequisite.py)"]
    n8["test_every_update_schema_refuses_a_scheduler_date_with_the_schedule_route (backend/tests/test_task_update_scheduler_dates.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_agent.md"
    click n1 "../modules/schemas_task.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/routers_agent_planning.md"
    click n5 "../modules/agent_planning_service.md"
    click n6 "../modules/agent_service.md"
    click n7 "../modules/test_start_on_accepted_prerequisite.md"
    click n8 "../modules/test_task_update_scheduler_dates.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `claim_generation`, `claim_id`, `expected_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TaskUpdate` | [schemas_task](../modules/schemas_task.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `update_task` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `patch_agent_task` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `patch_planning_task` | type_reference | [routers_agent_planning](../modules/routers_agent_planning.md) | — |
| `AgentPlanningService.patch_task` | type_reference | [agent_planning_service](../modules/agent_planning_service.md) | — |
| `AgentService.patch_task` | type_reference | [agent_service](../modules/agent_service.md) | — |
| `test_a_worker_and_a_pm_agent_start_on_an_accepted_prerequisite` | call | [test_start_on_accepted_prerequisite](../modules/test_start_on_accepted_prerequisite.md) | 1 |
| `test_every_update_schema_refuses_a_scheduler_date_with_the_schedule_route` | type_reference | [test_task_update_scheduler_dates](../modules/test_task_update_scheduler_dates.md) | — |
