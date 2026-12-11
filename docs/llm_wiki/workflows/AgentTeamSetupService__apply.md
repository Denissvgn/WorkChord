# AgentTeamSetupService__apply

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._apply`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_team_setup.parse_agent_team_master`
3. `commands.current_command`
4. `agent_team_setup.AgentTeamPlanRequest`
5. `commands.commit_or_flush`
6. `agent_team_setup.load_stored_agent_team_member`
7. `agent_team_setup.load_stored_agent_team_master`
8. `agent_team_setup.AgentTeamActionReceipt`
9. `agent_team_setup.load_stored_agent_team_member`
10. `agent_team_setup.load_stored_agent_team_master`
11. `agent_team_setup.AgentTeamApplyResponse`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._apply`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
