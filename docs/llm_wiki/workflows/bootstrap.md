# bootstrap

**Entry point:** `identity.bootstrap`
**Modules involved:** [admin_key_usage](../modules/admin_key_usage.md), [app_authority](../modules/app_authority.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [routers_identity](../modules/routers_identity.md), [time](../modules/time.md)

> Make a signed-in person the first owner, with the admin key; only while no person is an admin.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `admin_key_usage.record_admin_key_use`
2. `identity_service.require_identity_writes`
3. `app_authority.internal_authority`
4. `app_authority.AuthorityError`
5. `app_authority.AuthorityError`
6. `app_authority.AuthorityError`
7. `app_authority.AuthorityError`
8. `models_identity.WorkspaceMembership`
9. `time.utc_now`
10. `models_identity.CommandAudit`

## Touches

- [admin_key_usage](../modules/admin_key_usage.md)
- [app_authority](../modules/app_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `identity.bootstrap`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
