# ProjectCreate

**Location:** `backend/app/schemas/project.py:121`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_project](../modules/schemas_project.md)

## Description

Schema for creating a project.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `team_override_id` | `int \| None` | `team_override_id` | No | Yes | `None` | gt=0 | — | — |
| `timezone` | `WorkingZone` | `timezone` | No | No | `'UTC'` | — | — | — |
| `require_different_review_publisher` | `bool` | `require_different_review_publisher` | No | No | `False` | — | — | — |
| `routing_conflict_mode` | `Literal['refuse', 'warn']` | `routing_conflict_mode` | No | No | `'refuse'` | — | — | Whether task routing that conflicts with the review policy is refused or saved with a warning. |
| `name` | `str` | `name` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `description` | `Optional[str]` | `description` | No | Yes | `None` | — | — | — |
| `status` | `ProjectStatus` | `status` | No | No | `ProjectStatus.PLANNED` | — | — | — |
| `health` | `ProjectHealth` | `health` | No | No | `ProjectHealth.UNKNOWN` | — | — | — |
| `owner_id` | `Optional[int]` | `owner_id` | No | Yes | `None` | — | — | — |
| `owner_profile_id` | `Optional[int]` | `owner_profile_id` | No | Yes | `None` | — | — | — |
| `initiative_id` | `Optional[int]` | `initiative_id` | No | Yes | `None` | — | — | — |
| `start_date` | `Optional[date]` | `start_date` | No | Yes | `None` | — | — | — |
| `target_date` | `Optional[date]` | `target_date` | No | Yes | `None` | — | — | — |
| `sort_order` | `int` | `sort_order` | No | No | `0` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectCreate (backend/app/schemas/project.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["create_project (backend/app/routers/agent_planning.py)"]
    n4["create_project (backend/app/routers/projects.py)"]
    n5["backend/app/schemas/__init__.py"]
    n6["AgentPlanningService.create_project (backend/app/services/agent_planning_service.py)"]
    n7["ProjectService.create (backend/app/services/project_service.py)"]
    n8["test_scope_and_imports (backend/tests/test_operating_teams.py)"]
    n9["test_shared_profile_never_grants_sibling_membership (backend/tests/test_operating_teams.py)"]
    n10["test_project_zone_drives_actual_manual_day_and_metric_day (backend/tests/test_project_working_timezone.py)"]
    n11["test_deleted_project_time_is_not_visible_to_replacement_manager (backend/tests/test_time_reports.py)"]
    n12["test_retained_titles_notes_and_corrections_never_attach_to_replacement_scope (backend/tests/test_time_reports.py)"]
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
    click n0 "../modules/schemas_project.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent_planning.md"
    click n4 "../modules/projects.md"
    click n5 "../modules/schemas___init__.md"
    click n6 "../modules/agent_planning_service.md"
    click n7 "../modules/project_service.md"
    click n8 "../modules/test_operating_teams.md"
    click n9 "../modules/test_operating_teams.md"
    click n10 "../modules/test_project_working_timezone.md"
    click n11 "../modules/test_time_reports.md"
    click n12 "../modules/test_time_reports.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_project](../modules/schemas_project.md) | 0 | `description`, `health`, `initiative_id`, `name`, `owner_id`, `owner_profile_id`, `require_different_review_publisher`, `routing_conflict_mode`, `sort_order`, `start_date`, `status`, `target_date` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `create_project` | type_reference | [routers_agent_planning](../modules/routers_agent_planning.md) | — |
| `create_project` | type_reference | [projects](../modules/projects.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `AgentPlanningService.create_project` | type_reference | [agent_planning_service](../modules/agent_planning_service.md) | — |
| `ProjectService.create` | type_reference | [project_service](../modules/project_service.md) | — |
| `test_scope_and_imports` | call | [test_operating_teams](../modules/test_operating_teams.md) | 3 |
| `test_shared_profile_never_grants_sibling_membership` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
| `test_project_zone_drives_actual_manual_day_and_metric_day` | call | [test_project_working_timezone](../modules/test_project_working_timezone.md) | 1 |
| `test_deleted_project_time_is_not_visible_to_replacement_manager` | call | [test_time_reports](../modules/test_time_reports.md) | 2 |
| `test_retained_titles_notes_and_corrections_never_attach_to_replacement_scope` | call | [test_time_reports](../modules/test_time_reports.md) | 2 |
