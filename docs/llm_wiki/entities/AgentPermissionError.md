# AgentPermissionError

**Location:** `backend/app/services/agent_service.py:81`
**Kind:** Class
**Bases:** `Exception`
**Module:** [agent_service](../modules/agent_service.md)

## Description

Raised when an agent lacks a required scope.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentPermissionError (backend/app/services/agent_service.py)"]
    n1["Exception"]
    n2["AgentTeamCallerUnboundError (backend/app/services/agent_team_setup_service.py)"]
    n3["AgentTeamSetupPermissionError (backend/app/services/agent_team_setup_service.py)"]
    n4["get_execution_usage_summary (backend/app/mcp_agent_tools.py)"]
    n5["_require_scope_requirement (backend/app/mcp_server.py)"]
    n6["backend/app/routers/agent.py"]
    n7["backend/app/routers/agent_planning.py"]
    n8["AgentModelCatalogService._execute (backend/app/services/agent_model_catalog_service.py)"]
    n9["AgentModelCatalogService._require_read (backend/app/services/agent_model_catalog_service.py)"]
    n10["AgentPlanningService._execute (backend/app/services/agent_planning_service.py)"]
    n11["AgentRoutingService._require_assessment_write (backend/app/services/agent_routing_service.py)"]
    n12["AgentRoutingService._require_read (backend/app/services/agent_routing_service.py)"]
    n13["AgentRoutingService.preview_task_routing (backend/app/services/agent_routing_service.py)"]
    n14["AgentRoutingService.validate_assignment_selection (backend/app/services/agent_routing_service.py)"]
    n15["AgentService._validate_run_fence (backend/app/services/agent_service.py)"]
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
    n14 --> n0
    n15 --> n0
    click n0 "../modules/agent_service.md"
    click n2 "../modules/agent_team_setup_service.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/mcp_agent_tools.md"
    click n5 "../modules/mcp_server.md"
    click n6 "../modules/routers_agent.md"
    click n7 "../modules/routers_agent_planning.md"
    click n8 "../modules/agent_model_catalog_service.md"
    click n9 "../modules/agent_model_catalog_service.md"
    click n10 "../modules/agent_planning_service.md"
    click n11 "../modules/agent_routing_service.md"
    click n12 "../modules/agent_routing_service.md"
    click n13 "../modules/agent_routing_service.md"
    click n14 "../modules/agent_routing_service.md"
    click n15 "../modules/agent_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_service](../modules/agent_service.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |
| Subclass | `AgentTeamCallerUnboundError` | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Subclass | `AgentTeamSetupPermissionError` | [agent_team_setup_service](../modules/agent_team_setup_service.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_execution_usage_summary` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `_require_scope_requirement` | call | [mcp_server](../modules/mcp_server.md) | 1 |
| `agent` | import | [routers_agent](../modules/routers_agent.md) | — |
| `agent_planning` | import | [routers_agent_planning](../modules/routers_agent_planning.md) | — |
| `AgentModelCatalogService._execute` | call | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | 1 |
| `AgentModelCatalogService._require_read` | call | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | 1 |
| `AgentPlanningService._execute` | call | [agent_planning_service](../modules/agent_planning_service.md) | 1 |
| `AgentRoutingService._require_assessment_write` | call | [agent_routing_service](../modules/agent_routing_service.md) | 2 |
| `AgentRoutingService._require_read` | call | [agent_routing_service](../modules/agent_routing_service.md) | 1 |
| `AgentRoutingService.preview_task_routing` | call | [agent_routing_service](../modules/agent_routing_service.md) | 1 |
| `AgentRoutingService.validate_assignment_selection` | call | [agent_routing_service](../modules/agent_routing_service.md) | 1 |
| `AgentService._validate_run_fence` | call | [agent_service](../modules/agent_service.md) | 1 |

> References: showing 12 of 52 logical references; 40 omitted by the 12-row generated summary limit.
