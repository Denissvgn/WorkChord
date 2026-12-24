# AgentWorkService_release_recovery

**Entry point:** `agent_work_service.AgentWorkService.release_recovery`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), [retained_work](../modules/retained_work.md), [schemas_agent](../modules/schemas_agent.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> End stale execution ownership and leave the task active and unowned.

The release takes the same ownership fence as a requeue and refuses healthy
ownership, but gives the work to no one. Readiness is required to receive
work, never to lose it, so every owner only has to belong to the caller's
team, whether it is ready, stale or disabled.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `not_found.NotFoundError`
3. `agent_service.AgentConflictError`
4. `agent_service.AgentConflictError`
5. `task_service.TaskVersionConflictError`
6. `agent_service.AgentConflictError`
7. `agent_service.AgentConflictError`
8. `agent_service.AgentConflictError`
9. `agent_service.AgentConflictError`
10. `agent_service.AgentConflictError`
11. `agent_service.AgentConflictError`
12. `retained_work.unstarted_output`
13. `time.utc_now`
14. `agent_service.AgentConflictError`
15. `schemas_agent.AgentRecoveryReleaseResponse`
16. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [retained_work](../modules/retained_work.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.release_recovery`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
