# agent_deletion

**Entry point:** `agent_deletion.agent_deletion`
**Modules involved:** [agent_deletion](../modules/agent_deletion.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [schemas_team](../modules/schemas_team.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `schemas_team.AgentDeletionPreview`
3. `commands.PlanningConflict`
4. `models_agent.TaskEvent`
5. `models_agent.TaskEvent`

## Touches

- [agent_deletion](../modules/agent_deletion.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [schemas_team](../modules/schemas_team.md)

## Behavior

This workflow starts at `agent_deletion.agent_deletion`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
