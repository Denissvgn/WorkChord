# AgentTeamSetupService__apply_extra_scopes

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._apply_extra_scopes`
**Modules involved:** [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md)

> Apply a confirmed keep_extra_scopes or revoke_extra_scopes action.

Keeping changes no scope: it stores the confirmation on the member, so
this and every later apply keeps the listed privileged extras the
actor still holds. Revoking removes exactly the extras the plan listed
that the actor still holds, never a preset scope, and forgets their
confirmation.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.actor_scopes`
2. `admin_read.record_admin_read_grant`
3. `agent_service.actor_scopes`
4. `commands.commit_or_flush`

## Touches

- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._apply_extra_scopes`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
