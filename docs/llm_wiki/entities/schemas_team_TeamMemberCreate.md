# TeamMemberCreate

**Location:** `backend/app/schemas/team.py:137`
**Kind:** Pydantic model
**Bases:** `PlanningInputRevisions`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

Schema for creating a team member.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `name` | `str` | `name` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `position` | `str` | `position` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `email` | `Optional[str]` | `email` | No | Yes | `None` | max_length=255 | — | — |
| `agent_id` | `int \| None` | `agent_id` | No | Yes | `None` | gt=0; strict=True | — | — |
| `profile_id` | `Optional[int]` | `profile_id` | No | Yes | `None` | — | — | — |
| `availability_percent` | `float` | `availability_percent` | No | No | `100.0` | ge=0; le=100 | — | — |
| `professionalism_coefficient` | `float` | `professionalism_coefficient` | No | No | `1.0` | ge=0.5; le=5.0 | — | — |
| `operational_utilization` | `float` | `operational_utilization` | No | No | `20.0` | ge=0; le=100 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberCreate (backend/app/schemas/team.py)"]
    n1["PlanningInputRevisions (backend/app/schemas/planning_inputs.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["create_team_member (backend/app/routers/agent_planning.py)"]
    n4["_process_import (backend/app/routers/export.py)"]
    n5["_validate_snapshot_task_payloads (backend/app/routers/snapshots.py)"]
    n6["create_team_member (backend/app/routers/team.py)"]
    n7["backend/app/schemas/__init__.py"]
    n8["AgentPlanningService.create_team_member (backend/app/services/agent_planning_service.py)"]
    n9["TeamService.create (backend/app/services/team_service.py)"]
    n10["capture_then_add (backend/tests/test_allocation_recovery.py)"]
    n11["test_deleted_allocation_restore_preserves_replacement_global_owner (backend/tests/test_allocation_recovery.py)"]
    n12["test_operator_rest_restore_reconciles_exact_allocation_membership (backend/tests/test_allocation_recovery.py)"]
    n13["test_snapshot_refuses_reused_profile_lifetime (backend/tests/test_allocation_recovery.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/schemas_team.md"
    click n1 "../modules/planning_inputs.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent_planning.md"
    click n4 "../modules/export.md"
    click n5 "../modules/snapshots.md"
    click n6 "../modules/routers_team.md"
    click n7 "../modules/schemas___init__.md"
    click n8 "../modules/agent_planning_service.md"
    click n9 "../modules/team_service.md"
    click n10 "../modules/test_allocation_recovery.md"
    click n11 "../modules/test_allocation_recovery.md"
    click n12 "../modules/test_allocation_recovery.md"
    click n13 "../modules/test_allocation_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `agent_id`, `availability_percent`, `email`, `name`, `operational_utilization`, `position`, `professionalism_coefficient`, `profile_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningInputRevisions` | [planning_inputs](../modules/planning_inputs.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `create_team_member` | type_reference | [routers_agent_planning](../modules/routers_agent_planning.md) | — |
| `_process_import` | call | [export](../modules/export.md) | 1 |
| `_validate_snapshot_task_payloads` | call | [snapshots](../modules/snapshots.md) | 1 |
| `create_team_member` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `AgentPlanningService.create_team_member` | type_reference | [agent_planning_service](../modules/agent_planning_service.md) | — |
| `TeamService.create` | type_reference | [team_service](../modules/team_service.md) | — |
| `capture_then_add` | call | [test_allocation_recovery](../modules/test_allocation_recovery.md) | 1 |
| `test_deleted_allocation_restore_preserves_replacement_global_owner` | call | [test_allocation_recovery](../modules/test_allocation_recovery.md) | 2 |
| `test_operator_rest_restore_reconciles_exact_allocation_membership` | call | [test_allocation_recovery](../modules/test_allocation_recovery.md) | 1 |
| `test_snapshot_refuses_reused_profile_lifetime` | call | [test_allocation_recovery](../modules/test_allocation_recovery.md) | 1 |

> References: showing 12 of 16 logical references; 4 omitted by the 12-row generated summary limit.
