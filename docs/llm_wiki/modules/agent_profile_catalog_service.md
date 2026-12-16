# agent_profile_catalog_service Module

**Path:** `backend/app/services/agent_profile_catalog_service.py`

## Description

Code-owned capability catalog, profile presets, and explainable agent routes.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.commands` | `commit_or_flush` |
| `app.models.team_member` | `TeamMemberProfile`, `TeamMemberProfileSkill` |
| `app.services.agent_routing_policy` | `CAPABILITY_LABEL_SKILL_KEYS`, `ROUTING_SKILL_DEFINITIONS` |
| `sqlalchemy` | `select` |
| `sqlalchemy.exc` | `IntegrityError` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `selectinload` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/demo_workspace.py"]
    n1["backend/app/commands.py"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["backend/app/models/team_member.py"]
    n4["backend/app/routers/agent_catalog.py"]
    n5["backend/app/services/agent_planning_service.py"]
    n6["backend/app/services/agent_profile_catalog_service.py"]
    n7["backend/app/services/agent_routing_policy.py"]
    n8["backend/app/services/agent_team_setup_service.py"]
    n9["backend/tests/test_agent_routing_contract.py"]
    n10["backend/tests/test_agent_team_setup.py"]
    n0 --> n3
    n0 --> n6
    n0 --> n8
    n2 --> n1
    n2 --> n5
    n2 --> n6
    n2 --> n8
    n4 --> n5
    n4 --> n6
    n5 --> n1
    n5 --> n3
    n5 --> n6
    n6 --> n1
    n6 --> n3
    n6 --> n7
    n8 --> n1
    n8 --> n3
    n8 --> n6
    n9 --> n6
    n9 --> n7
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n6
    n10 --> n7
    n10 --> n8
    click n0 "../modules/demo_workspace.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/team_member.md"
    click n4 "../modules/agent_catalog.md"
    click n5 "../modules/agent_planning_service.md"
    click n6 "../modules/agent_profile_catalog_service.md"
    click n7 "../modules/agent_routing_policy.md"
    click n8 "../modules/agent_team_setup_service.md"
    click n9 "../modules/test_agent_routing_contract.md"
    click n10 "../modules/test_agent_team_setup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [demo_workspace](../modules/demo_workspace.md) |
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [agent_catalog](../modules/agent_catalog.md) |
| Inbound | [agent_planning_service](../modules/agent_planning_service.md) |
| Inbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Inbound | [test_agent_routing_contract](../modules/test_agent_routing_contract.md) |
| Inbound | [test_agent_team_setup](../modules/test_agent_team_setup.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [agent_routing_policy](../modules/agent_routing_policy.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentProfileCatalogService](../entities/AgentProfileCatalogService.md) | 285 | — | Expose and apply stable capability/profile presets without granting permissions. |
