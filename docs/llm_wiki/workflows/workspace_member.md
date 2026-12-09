# workspace_member

**Entry point:** `identity.workspace_member`
**Modules involved:** [admin_elevation](../modules/admin_elevation.md), [app_authority](../modules/app_authority.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [routers_identity](../modules/routers_identity.md), [time](../modules/time.md)

> Grant, change or revoke a workspace role.

The admin roles (owner and operator) are granted and revoked only by a
signed-in owner or the admin key. At least one enabled human owner remains
unless the admin key makes the change.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.require_workspace_admin_authority`
2. `identity_service.require_identity_writes`
3. `app_authority.AuthorityError`
4. `app_authority.internal_authority`
5. `app_authority.AuthorityError`
6. `app_authority.AuthorityError`
7. `app_authority.AuthorityError`
8. `time.utc_now`
9. `models_identity.WorkspaceMembership`
10. `time.utc_now`
11. `models_identity.CommandAudit`
12. `admin_elevation.end_elevation`

## Touches

- [admin_elevation](../modules/admin_elevation.md)
- [app_authority](../modules/app_authority.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `identity.workspace_member`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
