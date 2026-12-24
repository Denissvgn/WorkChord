# get_agent_capabilities__ccb60955a3da

**Entry point:** `mcp_agent_tools.get_agent_capabilities`
**Modules involved:** [agent_contract](../modules/agent_contract.md), [agent_routing_rollout](../modules/agent_routing_rollout.md), [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [agent_work_service](../modules/agent_work_service.md), [app_project_access](../modules/app_project_access.md), [config](../modules/config.md), [mcp_agent_tools](../modules/mcp_agent_tools.md), [schemas_agent](../modules/schemas_agent.md), [task_domain_service](../modules/task_domain_service.md)

> MCP handler: return the authenticated v1 compatibility handshake.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_routing_rollout.AgentRoutingRolloutService.status`
2. `agent_routing_rollout.AgentRoutingRolloutService`
3. `agent_team_setup_service.AgentTeamSetupService.routing_readiness`
4. `agent_team_setup_service.AgentTeamSetupService`
5. `agent_routing_rollout.AgentRoutingRolloutService`
6. `agent_routing_rollout.AgentRoutingRolloutService`
7. `agent_contract.agent_contract_features`
8. `task_domain_service.domain_capabilities`
9. `config.get_settings`
10. `agent_service.actor_has_scope`
11. `agent_work_service.AgentWorkService`
12. `schemas_agent.AgentCapabilitiesResponse`
13. `agent_service.actor_scopes`
14. `app_project_access.db_project_access_notice`

## Touches

- [agent_contract](../modules/agent_contract.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_project_access](../modules/app_project_access.md)
- [config](../modules/config.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_domain_service](../modules/task_domain_service.md)

## Behavior

This workflow starts at `mcp_agent_tools.get_agent_capabilities`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
