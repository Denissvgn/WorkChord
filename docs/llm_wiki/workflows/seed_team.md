# seed_team

**Entry point:** `demo_workspace._seed_team`
**Modules involved:** [agent_profile_catalog_service](../modules/agent_profile_catalog_service.md), [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [demo_workspace](../modules/demo_workspace.md), [identity_service](../modules/identity_service.md), [schemas_agent](../modules/schemas_agent.md), [schemas_agent_planning](../modules/schemas_agent_planning.md), [schemas_supplier_quota](../modules/schemas_supplier_quota.md), [supplier_quota_service](../modules/supplier_quota_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `identity_service.initialize_control_plane`
2. `agent_team_setup_service.AgentTeamSetupService`
3. `agent_team_setup_service.AgentTeamSetupService.starting_points`
4. `supplier_quota_service.SupplierQuotaService`
5. `schemas_supplier_quota.SupplierAccountCreate`
6. `agent_profile_catalog_service.AgentProfileCatalogService.apply_preset`
7. `agent_profile_catalog_service.AgentProfileCatalogService`
8. `agent_service.AgentService`
9. `schemas_agent.AgentActorCreate`
10. `agent_team_setup_service.AgentTeamSetupService.plan`
11. `agent_team_setup.AgentTeamPlanRequest`
12. `agent_team_setup_service.AgentTeamSetupService.apply`
13. `agent_team_setup.AgentTeamApplyRequest`
14. `schemas_agent_planning.AgentPlanningCommandContext`
15. `agent_team_setup_service.AgentTeamSetupService.status`
16. `agent_team_setup_service.AgentTeamSetupService.acknowledge_runtime`
17. `agent_team_setup.AgentTeamRuntimeAcknowledgement`

## Touches

- [agent_profile_catalog_service](../modules/agent_profile_catalog_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [demo_workspace](../modules/demo_workspace.md)
- [identity_service](../modules/identity_service.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [schemas_supplier_quota](../modules/schemas_supplier_quota.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)

## Behavior

This workflow starts at `demo_workspace._seed_team`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
