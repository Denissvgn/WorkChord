# AgentTeamSetupService__account_ack_attempt

**Entry point:** `agent_team_setup_service.AgentTeamSetupService._account_ack_attempt`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [app_authority](../modules/app_authority.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [time](../modules/time.md)

> Count this acknowledgement attempt against the limit, and turn away a foreign identity.

A refused acknowledgement fails the request, and so the transaction it
runs in, which would roll a counter written there back and leave the
limit unreachable. Every attempt is therefore counted in its own short
session: the member row is locked, the attempt is counted (and a
returned identity other than the issued one is recorded as refused),
and that session commits. Nothing of the request's own transaction is
committed. The count belongs to the member row the authenticated actor
is bound to, so a replacement handoff, which binds a new actor and
starts from zero, is never held to an earlier handoff's count. This
runs before the request has written or locked anything, so the two
sessions cannot wait on each other, and concurrent attempts queue on
the member row lock and are counted once each.

The accounting session also authenticates the key itself, so it is the
only connection this request holds while it runs: the request session
has not queried yet. A pooled connection is never held while waiting
for a second one, so simultaneous acknowledgements cannot exhaust the
pool by each holding one and waiting for another.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.AgentService`
2. `agent_service.AgentService.authenticate_onboarding`
3. `agent_service.AgentService.authenticate`
4. `app_authority.internal_authority`
5. `identity_service.bind_verified_system`
6. `time.utc_now`
7. `app_authority.internal_authority`
8. `models_identity.Principal`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_team_setup_service.AgentTeamSetupService._account_ack_attempt`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
