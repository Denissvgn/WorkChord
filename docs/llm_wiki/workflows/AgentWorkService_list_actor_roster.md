# AgentWorkService_list_actor_roster

**Entry point:** `agent_work_service.AgentWorkService.list_actor_roster`
**Modules involved:** [agent_model_catalog_service](../modules/agent_model_catalog_service.md), [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [agent_work_service](../modules/agent_work_service.md), [app_project_access](../modules/app_project_access.md), [query_limits](../modules/query_limits.md), [review_workload](../modules/review_workload.md), [schemas_agent](../modules/schemas_agent.md)

> Return bounded exact-actor/profile/binding evidence without key material.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
2. `agent_team_setup_service.AgentTeamSetupService`
3. `query_limits.CollectionLimitExceededError`
4. `review_workload.workload_counts`
5. `app_project_access.actor_project_access`
6. `agent_model_catalog_service.AgentModelCatalogService`
7. `agent_model_catalog_service.AgentModelCatalogService.binding_response`
8. `schemas_agent.AgentActorRosterItem`
9. `schemas_agent.AgentActorWarning`
10. `agent_service.holds_refused_execution_scope`
11. `agent_service.actor_scopes`
12. `schemas_agent.AgentActorWarning`

## Touches

- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_project_access](../modules/app_project_access.md)
- [query_limits](../modules/query_limits.md)
- [review_workload](../modules/review_workload.md)
- [schemas_agent](../modules/schemas_agent.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.list_actor_roster`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
