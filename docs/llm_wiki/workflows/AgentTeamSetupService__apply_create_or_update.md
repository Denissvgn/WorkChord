# AgentTeamSetupService__apply_create_or_update

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._apply_create_or_update`
**Modules involved:** [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [agent_team_credentials](../modules/agent_team_credentials.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), [quota_coverage](../modules/quota_coverage.md), [services_operating_teams](../modules/services_operating_teams.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_operating_teams.teams_required`
2. `agent_team_credentials.CredentialDeliveryError`
3. `models_agent.AgentActor`
4. `agent_service.hash_api_key`
5. `models_agent.AgentTeamTopologyMember`
6. `quota_coverage.require_coverage`
7. `commands.commit_or_flush`
8. `commands.commit_or_flush`
9. `agent_team_setup.AgentTeamActionReceipt`
10. `models_agent.new_runtime_instance_id`
11. `services_operating_teams.teams_required`
12. `models_agent.AgentTeamTopologyMember`
13. `agent_team_setup.load_stored_agent_team_member`
14. `agent_service.actor_scopes`
15. `admin_read.record_admin_read_grant`
16. `agent_service.actor_scopes`
17. `quota_coverage.require_coverage`
18. `commands.commit_or_flush`
19. `agent_team_setup.AgentTeamActionReceipt`

## Touches

- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_credentials](../modules/agent_team_credentials.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [quota_coverage](../modules/quota_coverage.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._apply_create_or_update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

Changing a member’s role-package pin is blocked while that runtime has queued, accepted, or running work. The plan reports `member_has_live_work`; apply checks again and returns a conflict if live work remains.
