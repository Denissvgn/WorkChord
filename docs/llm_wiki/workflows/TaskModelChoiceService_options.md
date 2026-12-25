# TaskModelChoiceService_options

**Entry point:** `task_model_choice.TaskModelChoiceService.options`
**Modules involved:** [agent_dispatchability](../modules/agent_dispatchability.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [app_authority](../modules/app_authority.md), [quota_coverage](../modules/quota_coverage.md), [schemas_task_model_choice](../modules/schemas_task_model_choice.md), [services_operating_teams](../modules/services_operating_teams.md), [services_task_model_choice](../modules/services_task_model_choice.md), [supplier_capacity_service](../modules/supplier_capacity_service.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [task_routing_service](../modules/task_routing_service.md), [team_eligibility](../modules/team_eligibility.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `services_operating_teams.resolve_project_team`
3. `app_authority.internal_authority`
4. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
5. `agent_team_setup_service.AgentTeamSetupService`
6. `app_authority.internal_authority`
7. `app_authority.internal_authority`
8. `task_routing_service.check_routing`
9. `services_operating_teams.resolve_project_team`
10. `team_eligibility.project_actors`
11. `agent_dispatchability.requesting_dispatch_team`
12. `agent_dispatchability.profile_dispatchability`
13. `app_authority.internal_authority`
14. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
15. `agent_team_setup_service.AgentTeamSetupService`
16. `quota_coverage.resolve_coverage`
17. `quota_coverage.coverage_by_actor`
18. `supplier_limit_service.SupplierLimitService.binding_blockers`
19. `supplier_limit_service.SupplierLimitService`
20. `supplier_capacity_service.SupplierCapacityService.agent_capacities`
21. `supplier_capacity_service.SupplierCapacityService`
22. `supplier_quota_service.read_access`
23. `supplier_quota_service.quota_observation`
24. `task_routing_service.check_routing`
25. `schemas_task_model_choice.ModelOption`

## Touches

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [schemas_task_model_choice](../modules/schemas_task_model_choice.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_task_model_choice](../modules/services_task_model_choice.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_routing_service](../modules/task_routing_service.md)
- [team_eligibility](../modules/team_eligibility.md)

## Behavior

This workflow starts at `task_model_choice.TaskModelChoiceService.options`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
