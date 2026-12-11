# observe_team_cleanup

**Entry point:** `team_cleanup.observe_team_cleanup`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [schemas_team](../modules/schemas_team.md), [team_cleanup](../modules/team_cleanup.md), [team_service](../modules/team_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `team_service.TeamService.list_profiles`
2. `team_service.TeamService`
3. `agent_work_service.AgentWorkService.list_actor_roster`
4. `agent_work_service.AgentWorkService`
5. `schemas_team.TeamCleanupPreview`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [schemas_team](../modules/schemas_team.md)
- [team_cleanup](../modules/team_cleanup.md)
- [team_service](../modules/team_service.md)

## Behavior

This workflow starts at `team_cleanup.observe_team_cleanup`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
