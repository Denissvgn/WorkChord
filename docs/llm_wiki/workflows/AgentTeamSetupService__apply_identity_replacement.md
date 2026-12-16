# AgentTeamSetupService__apply_identity_replacement

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._apply_identity_replacement`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_credentials](../modules/agent_team_credentials.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [services_operating_teams](../modules/services_operating_teams.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_team_setup.AgentTeamActionReceipt`
2. `services_operating_teams.teams_required`
3. `models_agent.new_runtime_instance_id`
4. `agent_team_setup.AgentTeamActionReceipt`
5. `agent_team_credentials.CredentialDeliveryError`
6. `models_agent.AgentActor`
7. `agent_service.hash_api_key`
8. `commands.commit_or_flush`
9. `commands.commit_or_flush`
10. `agent_team_setup.AgentTeamActionReceipt`
11. `models_agent.new_runtime_instance_id`
12. `commands.commit_or_flush`
13. `agent_team_setup.AgentTeamActionReceipt`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_credentials](../modules/agent_team_credentials.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._apply_identity_replacement`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
