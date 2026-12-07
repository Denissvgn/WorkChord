# seed_team

**Entry point:** `demo_workspace._seed_team`
**Modules involved:** [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [demo_workspace](../modules/demo_workspace.md), [identity_service](../modules/identity_service.md), [schemas_agent_planning](../modules/schemas_agent_planning.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `identity_service.initialize_control_plane`
2. `agent_team_setup_service.AgentTeamSetupService`
3. `agent_team_setup_service.AgentTeamSetupService.starting_points`
4. `agent_team_setup_service.AgentTeamSetupService.plan`
5. `agent_team_setup.AgentTeamPlanRequest`
6. `agent_team_setup_service.AgentTeamSetupService.apply`
7. `agent_team_setup.AgentTeamApplyRequest`
8. `schemas_agent_planning.AgentPlanningCommandContext`
9. `agent_team_setup_service.AgentTeamSetupService.status`
10. `agent_team_setup_service.AgentTeamSetupService.acknowledge_runtime`
11. `agent_team_setup.AgentTeamRuntimeAcknowledgement`

## Touches

- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [demo_workspace](../modules/demo_workspace.md)
- [identity_service](../modules/identity_service.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)

## Behavior

This workflow starts at `demo_workspace._seed_team`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
