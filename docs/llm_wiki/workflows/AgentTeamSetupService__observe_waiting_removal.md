# AgentTeamSetupService__observe_waiting_removal

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._observe_waiting_removal`
**Modules involved:** [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [agent_work_service](../modules/agent_work_service.md), [not_found](../modules/not_found.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_team_setup.load_stored_agent_team_master`
2. `not_found.NotFoundError`
3. `agent_work_service.AgentWorkService.held_work`
4. `agent_work_service.AgentWorkService`
5. `agent_team_setup.AgentTeamWaitingRemovalPreview`
6. `agent_team_setup.AgentTeamRemovalAgent`

## Touches

- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [not_found](../modules/not_found.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._observe_waiting_removal`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
