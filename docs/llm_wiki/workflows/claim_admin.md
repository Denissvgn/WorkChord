# claim_admin

**Entry point:** `identity.claim_admin`
**Modules involved:** [admin_key_usage](../modules/admin_key_usage.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [routers_identity](../modules/routers_identity.md), [security](../modules/security.md), [time](../modules/time.md)

> Become the workspace owner by presenting the admin key from your own session.

For a server where no person administers the workspace yet. It succeeds
only while no enabled person holds the owner or operator role; afterwards
it is refused with ``admin_already_present``. The key travels in the body,
never in the header, so the request carries one identity: the caller's.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.AuthorityError`
2. `identity_service.require_identity_writes`
3. `config.get_settings`
4. `app_authority.AuthorityError`
5. `security.admin_api_key_is_valid`
6. `app_authority.AuthorityError`
7. `time.utc_now`
8. `app_authority.internal_authority`
9. `admin_key_usage.admin_key_client_kind`
10. `app_authority.AuthorityError`
11. `app_authority.AuthorityError`
12. `models_identity.WorkspaceMembership`
13. `models_identity.CommandAudit`

## Touches

- [admin_key_usage](../modules/admin_key_usage.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [security](../modules/security.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `identity.claim_admin`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
