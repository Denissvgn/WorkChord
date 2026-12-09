# AgentTeamSetupService_acknowledge_runtime

**Entry point:** `agent_team_setup_service.AgentTeamSetupService.acknowledge_runtime`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [app_authority](../modules/app_authority.md), [identity_service](../modules/identity_service.md)

> Accept only the exact restricted onboarding handoff acknowledgement.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentService`
2. `agent_service.AgentService.authenticate_onboarding`
3. `agent_service.AgentService.authenticate`
4. `agent_service.AgentPermissionError`
5. `app_authority.internal_authority`
6. `agent_service.AgentPermissionError`
7. `identity_service.bind_verified_system`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [identity_service](../modules/identity_service.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService.acknowledge_runtime`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

A member whose stored contract breaks today's role rules is refused with `agent_team_ack_contract_outdated` before the handoff identity is compared, so the reason is the same whichever handoff the runtime holds. Other members acknowledge normally.
