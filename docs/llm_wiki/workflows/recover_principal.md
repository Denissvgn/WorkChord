# recover_principal

**Entry point:** `identity.recover_principal`
**Modules involved:** [app_authority](../modules/app_authority.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [routers_identity](../modules/routers_identity.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `http_authority.require_workspace_admin_authority`
2. `identity_service.require_identity_writes`
3. `app_authority.internal_authority`
4. `app_authority.AuthorityError`
5. `app_authority.AuthorityError`
6. `app_authority.AuthorityError`
7. `time.utc_now`
8. `models_identity.CommandAudit`

## Touches

- [app_authority](../modules/app_authority.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `identity.recover_principal`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
