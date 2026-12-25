# AgentWorkService__work_item

**Entry point:** `agent_work_service.AgentWorkService._work_item`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [execution_planning_window](../modules/execution_planning_window.md), [schemas_agent](../modules/schemas_agent.md), [task_approval_service](../modules/task_approval_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentConflictError`
2. `execution_planning_window.window_authority_matches`
3. `time.as_utc`
4. `time.as_utc`
5. `delivery_dependency_service.DeliveryDependencyService.holds`
6. `delivery_dependency_service.DeliveryDependencyService`
7. `task_approval_service.annotate`
8. `schemas_agent.AgentWorkItem`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_approval_service](../modules/task_approval_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._work_item`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
