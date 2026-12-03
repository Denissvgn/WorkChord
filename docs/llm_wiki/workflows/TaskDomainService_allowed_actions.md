# TaskDomainService_allowed_actions

**Entry point:** `task_domain_service.TaskDomainService.allowed_actions`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [manual_provenance_service](../modules/manual_provenance_service.md), [refusal_next_steps](../modules/refusal_next_steps.md), [schemas_task_domain](../modules/schemas_task_domain.md), [task_brief_service](../modules/task_brief_service.md), [task_domain_service](../modules/task_domain_service.md), [task_postponement_service](../modules/task_postponement_service.md), [task_replacement_service](../modules/task_replacement_service.md), [task_root_blocker_service](../modules/task_root_blocker_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `delivery_dependency_service.DeliveryDependencyService.ready`
2. `delivery_dependency_service.DeliveryDependencyService`
3. `task_root_blocker_service.TaskRootBlockerService.root_blocker`
4. `task_root_blocker_service.TaskRootBlockerService`
5. `task_replacement_service.replaced_by`
6. `task_replacement_service.replacing`
7. `task_brief_service.TaskBriefService.require_review`
8. `task_brief_service.TaskBriefService`
9. `task_postponement_service.postponement_actions`
10. `agent_work_service.AgentWorkService._start_blockers`
11. `agent_work_service.AgentWorkService`
12. `time.utc_now`
13. `time.as_utc`
14. `time.as_utc`
15. `time.utc_now`
16. `task_brief_service.TaskBriefService.require_review`
17. `task_brief_service.TaskBriefService`
18. `manual_provenance_service.provenance_blockers`
19. `refusal_next_steps.next_step_for`
20. `schemas_task_domain.TaskActionsResponse`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [schemas_task_domain](../modules/schemas_task_domain.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_postponement_service](../modules/task_postponement_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_root_blocker_service](../modules/task_root_blocker_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `task_domain_service.TaskDomainService.allowed_actions`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
