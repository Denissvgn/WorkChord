# IdentityService_issue_agent_admin_session

**Entry point:** `identity_service.IdentityService.issue_agent_admin_session`
**Modules involved:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [time](../modules/time.md), [user_session](../modules/user_session.md)

> Exchange an agent key holding admin:read for a short read-only browser session.

The session reads as the agent, never writes, lives for
``auth_agent_admin_session_seconds`` from now and is never renewed. Its
creation is audited; the token is not recorded anywhere but its hash.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `time.utc_now`
3. `app_authority.internal_authority`
4. `user_session.UserSession`
5. `models_identity.CommandAudit`

## Touches

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [time](../modules/time.md)
- [user_session](../modules/user_session.md)

## Behavior

This workflow starts at `identity_service.IdentityService.issue_agent_admin_session`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
