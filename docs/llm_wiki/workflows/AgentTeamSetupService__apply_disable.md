# AgentTeamSetupService__apply_disable

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._apply_disable`
**Modules involved:** [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_work_service.AgentWorkService`
2. `agent_work_service.AgentWorkService._lock_actors`
3. `agent_work_service.AgentWorkService.held_work`
4. `commands.commit_or_flush`
5. `agent_team_setup.AgentTeamActionReceipt`

## Touches

- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._apply_disable`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
