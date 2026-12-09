# AgentTeamSetupService__apply_create_or_update

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._apply_create_or_update`
**Modules involved:** [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [agent_team_credentials](../modules/agent_team_credentials.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_team_credentials.CredentialDeliveryError`
2. `models_agent.AgentActor`
3. `agent_service.hash_api_key`
4. `models_agent.AgentTeamTopologyMember`
5. `commands.commit_or_flush`
6. `commands.commit_or_flush`
7. `agent_team_setup.AgentTeamActionReceipt`
8. `models_agent.new_runtime_instance_id`
9. `models_agent.AgentTeamTopologyMember`
10. `agent_team_setup.load_stored_agent_team_member`
11. `agent_service.actor_scopes`
12. `admin_read.record_admin_read_grant`
13. `agent_service.actor_scopes`
14. `commands.commit_or_flush`
15. `agent_team_setup.AgentTeamActionReceipt`

## Touches

- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_credentials](../modules/agent_team_credentials.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._apply_create_or_update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

Changing a member’s role-package pin is blocked while that runtime has queued, accepted, or running work. The plan reports `member_has_live_work`; apply checks again and returns a conflict if live work remains.
