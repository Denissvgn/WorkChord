# confirm_local_admin

**Entry point:** `identity.confirm_local_admin`
**Modules involved:** [admin_elevation](../modules/admin_elevation.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [routers_identity](../modules/routers_identity.md)

> Confirm this trusted-local browser as workspace admin with a code minted on the server.

The session is admin until it ends and may make sensitive admin writes for
the step-up lifetime; a new code elevates it again. Admin writes from it
carry the returned CSRF token.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `app_authority.AuthorityError`
3. `identity_service.require_identity_writes`
4. `admin_elevation.confirm_local_admin`

## Touches

- [admin_elevation](../modules/admin_elevation.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [routers_identity](../modules/routers_identity.md)

## Behavior

This workflow starts at `identity.confirm_local_admin`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
