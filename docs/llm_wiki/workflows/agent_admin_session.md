# agent_admin_session

**Entry point:** `identity.agent_admin_session`
**Modules involved:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [routers_identity](../modules/routers_identity.md), [session_service](../modules/session_service.md)

> Exchange an agent key holding admin:read for a short, read-only admin browser session.

The session is a cookie for this browser. It reads what the agent's key
reads, admin screens included (redacted and audited as admin reads), and
sends nothing but reads and its own sign-out. It ends after the configured
lifetime and is never renewed; ask for a new one.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.AuthorityError`
2. `identity_service.IdentityService`
3. `session_service.get_client_ip`
4. `session_service._cookie_options`
5. `config.get_settings`
6. `config.get_settings`

## Touches

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [routers_identity](../modules/routers_identity.md)
- [session_service](../modules/session_service.md)

## Behavior

This workflow starts at `identity.agent_admin_session`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
