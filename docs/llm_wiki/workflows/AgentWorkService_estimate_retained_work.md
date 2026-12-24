# AgentWorkService_estimate_retained_work

**Entry point:** `agent_work_service.AgentWorkService.estimate_retained_work`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), [retained_work](../modules/retained_work.md), [schemas_agent](../modules/schemas_agent.md), [task_service](../modules/task_service.md)

> Review one retained candidate without starting work or changing its baseline.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentPermissionError`
2. `not_found.NotFoundError`
3. `app_authority.require_project`
4. `task_service.TaskVersionConflictError`
5. `agent_service.AgentConflictError`
6. `schemas_agent.AgentRetainedEstimateReceipt`
7. `retained_work.estimate_basis`
8. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [retained_work](../modules/retained_work.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.estimate_retained_work`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
