# AgentWorkService_get_task_context

**Entry point:** `agent_work_service.AgentWorkService.get_task_context`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [not_found](../modules/not_found.md), [schemas_agent](../modules/schemas_agent.md), [task_approval_service](../modules/task_approval_service.md), [time](../modules/time.md)

> Return complete worker context with brief and dependency states.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `not_found.NotFoundError`
3. `agent_service.actor_has_scope`
4. `agent_service.actor_has_scope`
5. `agent_service.AgentPermissionError`
6. `agent_service.AgentPermissionError`
7. `agent_service.actor_has_scope`
8. `agent_service.actor_has_scope`
9. `agent_service.AgentPermissionError`
10. `time.utc_now`
11. `time.utc_now`
12. `schemas_agent.AgentDependencyContext`
13. `agent_service.AgentService.get_task_timeline`
14. `agent_service.AgentService`
15. `delivery_dependency_service.DeliveryDependencyService.holds`
16. `delivery_dependency_service.DeliveryDependencyService`
17. `task_approval_service.annotate`
18. `delivery_merge_gate.merge_hold`
19. `schemas_agent.AgentTaskContextResponse`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [not_found](../modules/not_found.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_approval_service](../modules/task_approval_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.get_task_context`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
