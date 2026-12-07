# AgentTeamSetupService__acknowledge_runtime_locked

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._acknowledge_runtime_locked`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentPermissionError`
2. `agent_team_setup.load_stored_agent_team_member`
3. `time.utc_now`
4. `commands.commit_or_flush`
5. `agent_team_setup.AgentTeamRuntimeAcknowledgementResponse`
6. `agent_team_setup.load_stored_agent_team_master`
7. `time.utc_now`
8. `time.utc_now`
9. `commands.commit_or_flush`
10. `agent_team_setup.AgentTeamRuntimeAcknowledgementResponse`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._acknowledge_runtime_locked`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
