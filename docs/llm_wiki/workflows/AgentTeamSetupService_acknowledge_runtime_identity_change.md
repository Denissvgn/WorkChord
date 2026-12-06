# AgentTeamSetupService_acknowledge_runtime_identity_change

**Entry point:** `agent_team_setup_service.AgentTeamSetupService.acknowledge_runtime_identity_change`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [commands](../modules/commands.md), [time](../modules/time.md)

> Settle a member's changed runtime identity on an operator's word.

A change is recorded when a runtime acknowledges under another identity
than the one that held the seat. It stays until an operator who has
seen both identities acknowledges it here; nothing the runtime sends
settles it, so a takeover cannot hide itself by acknowledging again.
The command is audited under the operator's authority, and its event
names the member and both identities.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `time.utc_now`
3. `agent_team_setup.AgentTeamRuntimeIdentityChangeReceipt`
4. `commands.commit_or_flush`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [commands](../modules/commands.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService.acknowledge_runtime_identity_change`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
