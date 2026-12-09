# TeamMemberDetailResponse

**Location:** `backend/app/schemas/team.py:563`
**Kind:** Pydantic model
**Bases:** `TeamMemberResponse`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

A capacity row with its active dated adjustments.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `active_adjustments` | `list[CapacityAdjustmentResponse]` | `active_adjustments` | No | No | factory: `list` | — | — | Dated adjustments not withdrawn, in date order. Each replaces availability_percent on its dates; a date without one keeps the row's own percentage. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberDetailResponse (backend/app/schemas/team.py)"]
    n1["TeamMemberResponse (backend/app/schemas/team.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["get_team_member (backend/app/routers/team.py)"]
    n4["get_team_members (backend/app/routers/team.py)"]
    n5["backend/app/services/agent_planning_service.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_team.md"
    click n1 "../modules/schemas_team.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/routers_team.md"
    click n5 "../modules/agent_planning_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `active_adjustments` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TeamMemberResponse` | [schemas_team](../modules/schemas_team.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `get_team_member` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `get_team_members` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `agent_planning_service` | import | [agent_planning_service](../modules/agent_planning_service.md) | — |
