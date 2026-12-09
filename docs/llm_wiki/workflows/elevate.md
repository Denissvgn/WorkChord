# elevate

**Entry point:** `identity.elevate`
**Modules involved:** [admin_elevation](../modules/admin_elevation.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), [routers_identity](../modules/routers_identity.md), [session_service](../modules/session_service.md)

> Start a fresh sign-in that elevates this session for sensitive admin writes.

The person is sent to the identity provider to sign in again; the callback
elevates this session for the step-up lifetime and returns to return_to.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `app_authority.AuthorityError`
3. `session_service._get_session_by_token`
4. `app_authority.AuthorityError`
5. `http_authority.require_workspace_admin_authority`
6. `admin_elevation.refuse_if_rate_limited`
7. `identity_service.IdentityService`
8. `admin_elevation.record`
9. `session_service._cookie_options`

## Touches

- [admin_elevation](../modules/admin_elevation.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [routers_identity](../modules/routers_identity.md)
- [session_service](../modules/session_service.md)

## Behavior

This workflow starts at `identity.elevate`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
