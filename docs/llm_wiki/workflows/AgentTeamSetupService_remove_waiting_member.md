# AgentTeamSetupService_remove_waiting_member

**Entry point:** `agent_team_setup_service.AgentTeamSetupService.remove_waiting_member`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `not_found.NotFoundError`
3. `agent_service.hash_api_key`
4. `agent_team_setup.load_stored_agent_team_master`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService.remove_waiting_member`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
