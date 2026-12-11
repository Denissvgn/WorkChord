# AgentWorkService__release_actor_holdings

**Entry point:** `agent_work_service.AgentWorkService._release_actor_holdings`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [execution_planning_window](../modules/execution_planning_window.md), [schemas_agent](../modules/schemas_agent.md), [time](../modules/time.md)

> Cancel an actor's live assignments, end its runs and clear its claims on locked tasks.

Without ``release_healthy`` a current, uninterrupted assignment, claim and run of
the actor is refused rather than released.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentConflictError`
2. `time.utc_now`
3. `execution_planning_window.current_window`
4. `execution_planning_window.task_context`
5. `schemas_agent.AgentActorDrainResponse`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [schemas_agent](../modules/schemas_agent.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService._release_actor_holdings`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
