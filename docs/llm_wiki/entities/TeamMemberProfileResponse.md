# TeamMemberProfileResponse

**Location:** `backend/app/schemas/team.py:264`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

Schema for reusable team-member profile responses.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `seed_key` | `Optional[str]` | `seed_key` | No | Yes | `None` | — | — | — |
| `display_name` | `str` | `display_name` | Yes | No | — | — | — | — |
| `email` | `Optional[str]` | `email` | No | Yes | `None` | — | — | — |
| `headline` | `Optional[str]` | `headline` | No | Yes | `None` | — | — | — |
| `summary` | `Optional[str]` | `summary` | No | Yes | `None` | — | — | — |
| `notes` | `Optional[str]` | `notes` | No | Yes | `None` | — | — | — |
| `automation_enabled` | `bool` | `automation_enabled` | Yes | No | — | — | — | — |
| `profile_kind` | `str` | `profile_kind` | No | No | `'human'` | — | — | — |
| `assignment_modes` | `list[str]` | `assignment_modes` | No | No | factory: `list` | — | — | — |
| `skills` | `list[TeamMemberProfileSkillResponse]` | `skills` | No | No | factory: `list` | — | — | — |
| `merged_into_profile_id` | `Optional[int]` | `merged_into_profile_id` | No | Yes | `None` | — | — | Set on a merged profile: the profile it was merged into. A merged profile takes no new work or links. |
| `merged_at` | `Optional[datetime]` | `merged_at` | No | Yes | `None` | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `updated_at` | `datetime` | `updated_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileResponse (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["apply_agent_profile_preset (backend/app/routers/agent_catalog.py)"]
    n4["bind_team_member_profile_seed_key (backend/app/routers/team.py)"]
    n5["create_team_member_profile (backend/app/routers/team.py)"]
    n6["get_team_member_profile (backend/app/routers/team.py)"]
    n7["list_team_member_profiles (backend/app/routers/team.py)"]
    n8["update_team_member_profile (backend/app/routers/team.py)"]
    n9["backend/app/schemas/__init__.py"]
    n10["backend/app/services/agent_planning_service.py"]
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
    click n0 "../modules/schemas_team.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/agent_catalog.md"
    click n4 "../modules/routers_team.md"
    click n5 "../modules/routers_team.md"
    click n6 "../modules/routers_team.md"
    click n7 "../modules/routers_team.md"
    click n8 "../modules/routers_team.md"
    click n9 "../modules/schemas___init__.md"
    click n10 "../modules/agent_planning_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `assignment_modes`, `automation_enabled`, `created_at`, `display_name`, `email`, `headline`, `id`, `merged_at`, `merged_into_profile_id`, `notes`, `profile_kind`, `seed_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `apply_agent_profile_preset` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `bind_team_member_profile_seed_key` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `create_team_member_profile` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `get_team_member_profile` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `list_team_member_profiles` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `update_team_member_profile` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `agent_planning_service` | import | [agent_planning_service](../modules/agent_planning_service.md) | — |
