# AgentTeamSetupService_remove_team

**Entry point:** `agent_team_setup_service.AgentTeamSetupService.remove_team`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [schemas_agent](../modules/schemas_agent.md)

> Release held work and remove exactly one team's configuration and mappings.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `agent_work_service.AgentWorkService`
3. `schemas_agent.AgentActorUpdate`
4. `agent_service.hash_api_key`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [schemas_agent](../modules/schemas_agent.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService.remove_team`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
