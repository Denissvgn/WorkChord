# TeamMemberProfileSkill

**Location:** `backend/app/models/team_member.py:128`
**Kind:** Class
**Bases:** `Base`
**Module:** [team_member](../modules/team_member.md)

## Description

Structured skill or weakness attached to a reusable team-member profile.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `profile_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('team_member_profiles.id', ondelete='CASCADE'), nullable=False)` | — |
| `skill_key` | `Mapped[str]` | `mapped_column(String(120), nullable=False)` | — |
| `skill_name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `category` | `Mapped[Optional[str]]` | `mapped_column(String(120), nullable=True)` | — |
| `level` | `Mapped[int]` | `mapped_column(Integer, default=3, nullable=False)` | — |
| `interest` | `Mapped[int]` | `mapped_column(Integer, default=3, nullable=False)` | — |
| `is_weakness` | `Mapped[bool]` | `mapped_column(Boolean, default=False, nullable=False)` | — |
| `keywords_json` | `Mapped[list[Any]]` | `mapped_column(JSON, default=list, nullable=False)` | — |
| `notes` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |
| `profile` | `Mapped['TeamMemberProfile']` | `relationship('TeamMemberProfile', back_populates='skills')` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileSkill (backend/app/models/team_member.py)"]
    n1["Base (backend/app/database.py)"]
    n2["_seed_planning (backend/app/cli/demo_workspace.py)"]
    n3["backend/app/models/__init__.py"]
    n4["AgentProfileCatalogService.apply_preset (backend/app/services/agent_profile_catalog_service.py)"]
    n5["AssigneeRecommendationService._skill_matches (backend/app/services/assignee_recommendation_service.py)"]
    n6["backend/app/services/planning_input_context.py"]
    n7["TeamService.add_profile_skill (backend/app/services/team_service.py)"]
    n8["TeamService.update_profile_skill (backend/app/services/team_service.py)"]
    n9["_seed_roster_actors (backend/tests/test_agent_model_catalog_api.py)"]
    n10["test_rest_and_mcp_rosters_are_identical_and_secret_free (backend/tests/test_agent_model_catalog_api.py)"]
    n11["_routing_fixture (backend/tests/test_agent_routing_service.py)"]
    n12["test_verification_independence_requires_authoritative_profile_history (backend/tests/test_agent_routing_service.py)"]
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
    click n0 "../modules/team_member.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/agent_profile_catalog_service.md"
    click n5 "../modules/assignee_recommendation_service.md"
    click n6 "../modules/planning_input_context.md"
    click n7 "../modules/team_service.md"
    click n8 "../modules/team_service.md"
    click n9 "../modules/test_agent_model_catalog_api.md"
    click n10 "../modules/test_agent_model_catalog_api.md"
    click n11 "../modules/test_agent_routing_service.md"
    click n12 "../modules/test_agent_routing_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [team_member](../modules/team_member.md) | 0 | `category`, `created_at`, `id`, `interest`, `is_weakness`, `keywords_json`, `level`, `notes`, `profile`, `profile_id`, `skill_key`, `skill_name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_planning` | call | [demo_workspace](../modules/demo_workspace.md) | 3 |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `AgentProfileCatalogService.apply_preset` | call | [agent_profile_catalog_service](../modules/agent_profile_catalog_service.md) | 2 |
| `AssigneeRecommendationService._skill_matches` | type_reference | [assignee_recommendation_service](../modules/assignee_recommendation_service.md) | — |
| `planning_input_context` | import | [planning_input_context](../modules/planning_input_context.md) | — |
| `TeamService.add_profile_skill` | call | [team_service](../modules/team_service.md) | 1 |
| `TeamService.add_profile_skill` | type_reference | [team_service](../modules/team_service.md) | — |
| `TeamService.update_profile_skill` | type_reference | [team_service](../modules/team_service.md) | — |
| `_seed_roster_actors` | call | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) | 1 |
| `test_rest_and_mcp_rosters_are_identical_and_secret_free` | call | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) | 1 |
| `_routing_fixture` | call | [test_agent_routing_service](../modules/test_agent_routing_service.md) | 1 |
| `test_verification_independence_requires_authoritative_profile_history` | call | [test_agent_routing_service](../modules/test_agent_routing_service.md) | 1 |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.
