# check_reviewer

**Entry point:** `reviewer_feasibility.check_reviewer`
**Modules involved:** [agent_routing_rollout](../modules/agent_routing_rollout.md), [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [agent_work_service](../modules/agent_work_service.md), [app_authority](../modules/app_authority.md), [quota_coverage](../modules/quota_coverage.md), [retained_work](../modules/retained_work.md), [review_provenance](../modules/review_provenance.md), [reviewer_feasibility](../modules/reviewer_feasibility.md), [services_operating_teams](../modules/services_operating_teams.md), [supplier_limit_service](../modules/supplier_limit_service.md), [task_service](../modules/task_service.md), [team_eligibility](../modules/team_eligibility.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentPermissionError`
2. `agent_service.require_scope`
3. `app_authority.require_project`
4. `task_service.TaskVersionConflictError`
5. `services_operating_teams.resolve_project_team`
6. `review_provenance.different_publisher_required`
7. `retained_work.retained_work`
8. `app_authority.internal_authority`
9. `agent_team_setup_service.AgentTeamSetupService`
10. `agent_team_setup_service.AgentTeamSetupService.membership_boundary`
11. `team_eligibility.project_actors`
12. `team_eligibility.project_actors`
13. `agent_team_setup_service.AgentTeamSetupService.readiness_gate`
14. `agent_routing_rollout.AgentRoutingRolloutService`
15. `quota_coverage.coverage_by_actor`
16. `review_provenance.digest`
17. `supplier_limit_service.SupplierLimitService.binding_blockers`
18. `supplier_limit_service.SupplierLimitService`
19. `agent_work_service.AgentWorkService`
20. `agent_work_service.AgentWorkService._supervised_rework_ids`
21. `review_provenance.prospective_review_history`
22. `review_provenance.digest`

## Touches

- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [retained_work](../modules/retained_work.md)
- [review_provenance](../modules/review_provenance.md)
- [reviewer_feasibility](../modules/reviewer_feasibility.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [task_service](../modules/task_service.md)
- [team_eligibility](../modules/team_eligibility.md)

## Behavior

This workflow starts at `reviewer_feasibility.check_reviewer`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
