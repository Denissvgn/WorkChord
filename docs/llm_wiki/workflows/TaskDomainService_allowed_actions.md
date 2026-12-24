# TaskDomainService_allowed_actions

**Entry point:** `task_domain_service.TaskDomainService.allowed_actions`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [live_attempt](../modules/live_attempt.md), [manual_provenance_service](../modules/manual_provenance_service.md), [not_found](../modules/not_found.md), [refusal_next_steps](../modules/refusal_next_steps.md), [schemas_task_domain](../modules/schemas_task_domain.md), [task_approval_service](../modules/task_approval_service.md), [task_brief_service](../modules/task_brief_service.md), [task_domain_service](../modules/task_domain_service.md), [task_postponement_service](../modules/task_postponement_service.md), [task_replacement_service](../modules/task_replacement_service.md), [task_root_blocker_service](../modules/task_root_blocker_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `delivery_dependency_service.DeliveryDependencyService.ready`
3. `delivery_dependency_service.DeliveryDependencyService`
4. `task_approval_service.unmet_approval_gates`
5. `task_approval_service.gate_message`
6. `task_root_blocker_service.TaskRootBlockerService.root_blocker`
7. `task_root_blocker_service.TaskRootBlockerService`
8. `task_replacement_service.replaced_by`
9. `task_replacement_service.replacing`
10. `task_brief_service.TaskBriefService.require_review`
11. `task_brief_service.TaskBriefService`
12. `task_brief_service.TaskBriefService.require_held_acceptance`
13. `task_brief_service.TaskBriefService`
14. `task_postponement_service.postponement_actions`
15. `agent_work_service.AgentWorkService._start_blockers`
16. `agent_work_service.AgentWorkService`
17. `time.utc_now`
18. `live_attempt.only_observed_updates`
19. `time.as_utc`
20. `time.as_utc`
21. `time.utc_now`
22. `task_brief_service.TaskBriefService.require_review`
23. `task_brief_service.TaskBriefService`
24. `manual_provenance_service.provenance_blockers`
25. `task_approval_service.recorder_blockers`
26. `refusal_next_steps.next_step_for`
27. `schemas_task_domain.TaskActionsResponse`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [live_attempt](../modules/live_attempt.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [not_found](../modules/not_found.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [schemas_task_domain](../modules/schemas_task_domain.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_postponement_service](../modules/task_postponement_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_root_blocker_service](../modules/task_root_blocker_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `task_domain_service.TaskDomainService.allowed_actions`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
