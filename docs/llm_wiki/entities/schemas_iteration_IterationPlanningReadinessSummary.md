# IterationPlanningReadinessSummary

**Location:** `backend/app/schemas/iteration.py:251`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

Compact planning inputs used by persistent navigation.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `closure` | `IterationClosure` | `closure` | Yes | No | — | — | — | — |
| `iteration_id` | `int` | `iteration_id` | Yes | No | — | — | — | — |
| `calendar_name` | `str \| None` | `calendar_name` | No | Yes | `None` | — | — | — |
| `additional_calendar_ids` | `list[int]` | `additional_calendar_ids` | No | No | factory: `list` | — | — | — |
| `missing_calendar_years` | `list[int]` | `missing_calendar_years` | No | No | factory: `list` | — | — | — |
| `team_member_count` | `int` | `team_member_count` | Yes | No | — | — | — | — |
| `team_agent_count` | `int` | `team_agent_count` | No | No | `0` | — | — | — |
| `team_capacity_hours` | `float` | `team_capacity_hours` | Yes | No | — | — | — | — |
| `planned_hours` | `float` | `planned_hours` | No | No | `0.0` | — | — | — |
| `assigned_hours` | `float` | `assigned_hours` | No | No | `0.0` | — | — | — |
| `team_members_no_capacity` | `int` | `team_members_no_capacity` | Yes | No | — | — | — | — |
| `task_count` | `int` | `task_count` | Yes | No | — | — | — | — |
| `tasks_without_assignee` | `int` | `tasks_without_assignee` | Yes | No | — | — | — | — |
| `tasks_without_effort` | `int` | `tasks_without_effort` | Yes | No | — | — | — | — |
| `tasks_agent_without_capacity` | `int` | `tasks_agent_without_capacity` | No | No | `0` | — | — | — |
| `tasks_agent_definition_gaps` | `int` | `tasks_agent_definition_gaps` | No | No | `0` | — | — | — |
| `agent_definition_blockers` | `list[AgentDefinitionBlocker]` | `agent_definition_blockers` | No | No | factory: `list` | — | — | — |
| `tasks_waiting_on_owner_approval` | `int` | `tasks_waiting_on_owner_approval` | No | No | `0` | — | — | — |
| `owner_approval_waits` | `list[TaskOwnerApprovalWait]` | `owner_approval_waits` | No | No | factory: `list` | max_length=20 | — | — |
| `agent_rows_undispatchable` | `int` | `agent_rows_undispatchable` | No | No | `0` | — | — | — |
| `undispatchable_agent_rows` | `list[UndispatchableAgentRow]` | `undispatchable_agent_rows` | No | No | factory: `list` | — | — | — |
| `dispatch_team_key` | `str \| None` | `dispatch_team_key` | No | Yes | `None` | — | — | — |
| `quota_utilization` | `list[QuotaUtilization]` | `quota_utilization` | No | No | factory: `list` | — | — | — |
| `supplier_quota_issues` | `list[SupplierQuotaIssue]` | `supplier_quota_issues` | No | No | factory: `list` | — | — | — |
| `has_schedule` | `bool` | `has_schedule` | Yes | No | — | — | — | — |
| `risk_count` | `int` | `risk_count` | Yes | No | — | — | — | — |
| `inverted_dependencies` | `list[InvertedDependency]` | `inverted_dependencies` | No | No | factory: `list` | — | — | — |
| `checkpoints` | `list[PlanCheckpoint]` | `checkpoints` | No | No | factory: `list` | — | — | — |
| `checkpoints_done` | `int` | `checkpoints_done` | No | No | `0` | — | — | — |
| `checkpoints_total` | `int` | `checkpoints_total` | No | No | `6` | — | — | — |
| `quota_review` | `QuotaReview \| None` | `quota_review` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationPlanningReadinessSummary (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["get_iteration_plan_readiness (backend/app/routers/agent_planning.py)"]
    n4["get_iteration_planning_readiness (backend/app/routers/iterations.py)"]
    n5["IterationService.get_planning_readiness_summary (backend/app/services/iteration_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent_planning.md"
    click n4 "../modules/iterations.md"
    click n5 "../modules/iteration_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `additional_calendar_ids`, `agent_definition_blockers`, `agent_rows_undispatchable`, `assigned_hours`, `calendar_name`, `checkpoints`, `checkpoints_done`, `checkpoints_total`, `closure`, `dispatch_team_key`, `has_schedule`, `inverted_dependencies` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `get_iteration_plan_readiness` | type_reference | [routers_agent_planning](../modules/routers_agent_planning.md) | — |
| `get_iteration_planning_readiness` | type_reference | [iterations](../modules/iterations.md) | — |
| `IterationService.get_planning_readiness_summary` | call | [iteration_service](../modules/iteration_service.md) | 1 |
| `IterationService.get_planning_readiness_summary` | type_reference | [iteration_service](../modules/iteration_service.md) | — |
