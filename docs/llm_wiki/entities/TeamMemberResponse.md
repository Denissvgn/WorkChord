# TeamMemberResponse

**Location:** `backend/app/schemas/team.py:404`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

Schema for team member response.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | config_class |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `_assignee_profile_for_every_reader` | model | — | wrap | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `iteration_id` | `Optional[int]` | `iteration_id` | No | Yes | `None` | — | — | — |
| `profile_id` | `Optional[int]` | `profile_id` | No | Yes | `None` | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `position` | `str` | `position` | Yes | No | — | — | — | — |
| `email` | `Optional[str]` | `email` | No | Yes | `None` | — | — | — |
| `availability_percent` | `float` | `availability_percent` | Yes | No | — | — | — | — |
| `professionalism_coefficient` | `float` | `professionalism_coefficient` | Yes | No | — | — | — | — |
| `operational_utilization` | `float` | `operational_utilization` | Yes | No | — | — | — | — |
| `profile` | `Optional[TeamMemberProfileCompact]` | `profile` | No | Yes | `None` | — | — | — |
| `vacations` | `list[VacationResponse]` | `vacations` | No | No | `[]` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `_assignee_profile_for_every_reader` | `(data: Any, handler)` | `@model_validator(mode='wrap')`, `@classmethod` | Embed the reader-safe profile part when the reader cannot read the whole profile. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberResponse (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n2["TeamMemberDetailResponse (backend/app/schemas/team.py)"]
    n3["backend/app/mcp_agent_tools.py"]
    n4["create_team_member (backend/app/routers/team.py)"]
    n5["update_team_member (backend/app/routers/team.py)"]
    n6["backend/app/schemas/__init__.py"]
    n7["backend/app/services/agent_planning_service.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_team.md"
    click n2 "../modules/schemas_team.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/routers_team.md"
    click n5 "../modules/routers_team.md"
    click n6 "../modules/schemas___init__.md"
    click n7 "../modules/agent_planning_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 1 | `availability_percent`, `email`, `id`, `iteration_id`, `name`, `operational_utilization`, `position`, `professionalism_coefficient`, `profile`, `profile_id`, `vacations` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `TeamMemberDetailResponse` | [schemas_team](../modules/schemas_team.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `create_team_member` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `update_team_member` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `agent_planning_service` | import | [agent_planning_service](../modules/agent_planning_service.md) | — |
