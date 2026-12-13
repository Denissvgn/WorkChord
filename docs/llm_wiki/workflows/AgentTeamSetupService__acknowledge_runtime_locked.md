# AgentTeamSetupService__acknowledge_runtime_locked

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._acknowledge_runtime_locked`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md), [quota_coverage](../modules/quota_coverage.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentPermissionError`
2. `agent_service.AgentPermissionError`
3. `agent_team_setup.load_stored_agent_team_member`
4. `time.utc_now`
5. `commands.commit_or_flush`
6. `agent_team_setup.AgentTeamRuntimeAcknowledgementResponse`
7. `agent_team_setup.load_stored_agent_team_master`
8. `time.utc_now`
9. `quota_coverage.require_coverage`
10. `time.utc_now`
11. `commands.commit_or_flush`
12. `agent_team_setup.AgentTeamRuntimeAcknowledgementResponse`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)
- [quota_coverage](../modules/quota_coverage.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._acknowledge_runtime_locked`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
