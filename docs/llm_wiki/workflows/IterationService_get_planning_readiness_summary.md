# IterationService_get_planning_readiness_summary

**Entry point:** `iteration_service.IterationService.get_planning_readiness_summary`
**Modules involved:** [agent_definition_gaps](../modules/agent_definition_gaps.md), [app_authority](../modules/app_authority.md), [calendar_rules](../modules/calendar_rules.md), [capacity_service](../modules/capacity_service.md), [dependency_order](../modules/dependency_order.md), [iteration_service](../modules/iteration_service.md), [plan_checkpoints](../modules/plan_checkpoints.md), [quota_review](../modules/quota_review.md), [schemas_iteration](../modules/schemas_iteration.md), [services_work_metrics](../modules/services_work_metrics.md), [team_service](../modules/team_service.md)

> Return bounded aggregate planning inputs without loading task graphs.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_work_metrics.working_today`
2. `services_work_metrics.included_work_ids`
3. `team_service.TeamService.get_by_iteration`
4. `team_service.TeamService`
5. `team_service.TeamService.calculate_capacity`
6. `team_service.TeamService`
7. `capacity_service.CapacityService`
8. `capacity_service.CapacityService.schedule_issues`
9. `app_authority.internal_authority`
10. `dependency_order.inverted_saved_dependencies`
11. `agent_definition_gaps.agent_definition_gaps`
12. `calendar_rules.AnnualCalendars.for_iteration`
13. `plan_checkpoints.plan_checkpoints`
14. `schemas_iteration.IterationPlanningReadinessSummary`
15. `quota_review.current_review`

## Touches

- [agent_definition_gaps](../modules/agent_definition_gaps.md)
- [app_authority](../modules/app_authority.md)
- [calendar_rules](../modules/calendar_rules.md)
- [capacity_service](../modules/capacity_service.md)
- [dependency_order](../modules/dependency_order.md)
- [iteration_service](../modules/iteration_service.md)
- [plan_checkpoints](../modules/plan_checkpoints.md)
- [quota_review](../modules/quota_review.md)
- [schemas_iteration](../modules/schemas_iteration.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `iteration_service.IterationService.get_planning_readiness_summary`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
