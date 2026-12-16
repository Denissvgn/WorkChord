# AgentWorkService__start_blockers

**Entry point:** `agent_work_service.AgentWorkService._start_blockers`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [app_authority](../modules/app_authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [execution_planning_window](../modules/execution_planning_window.md), [retained_planning_output](../modules/retained_planning_output.md), [review_provenance](../modules/review_provenance.md), [services_work_metrics](../modules/services_work_metrics.md), [supplier_limit_service](../modules/supplier_limit_service.md), [task_approval_service](../modules/task_approval_service.md), [task_brief_service](../modules/task_brief_service.md), [team_eligibility](../modules/team_eligibility.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `execution_planning_window.window_authority_matches`
2. `review_provenance.ReworkReadCache`
3. `retained_planning_output.recovery_attestation_hint`
4. `time.as_utc`
5. `time.as_utc`
6. `team_eligibility.require_task_actor`
7. `supplier_limit_service.SupplierLimitService.blocker`
8. `supplier_limit_service.SupplierLimitService`
9. `services_work_metrics.effective_work_flags`
10. `app_authority.internal_authority`
11. `delivery_dependency_service.DeliveryDependencyService.holds`
12. `delivery_dependency_service.DeliveryDependencyService`
13. `task_approval_service.unmet_approval_gates`
14. `time.as_utc`
15. `time.as_utc`
16. `task_brief_service.brief_definition_blockers`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [review_provenance](../modules/review_provenance.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._start_blockers`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
