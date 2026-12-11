# apply_team_cleanup

**Entry point:** `team_cleanup.apply_team_cleanup`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [schemas_agent](../modules/schemas_agent.md), [team_cleanup](../modules/team_cleanup.md), [team_service](../modules/team_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `commands.PlanningConflict`
3. `agent_work_service.AgentWorkService`
4. `schemas_agent.AgentActorUpdate`
5. `team_service.TeamService`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [schemas_agent](../modules/schemas_agent.md)
- [team_cleanup](../modules/team_cleanup.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team_cleanup.apply_team_cleanup`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
