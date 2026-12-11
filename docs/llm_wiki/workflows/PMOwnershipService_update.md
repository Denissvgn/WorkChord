# PMOwnershipService_update

**Entry point:** `pm_ownership_service.PMOwnershipService.update`
**Modules involved:** [app_authority](../modules/app_authority.md), [identity_service](../modules/identity_service.md), [models_identity](../modules/models_identity.md), [models_pm](../modules/models_pm.md), [not_found](../modules/not_found.md), [pm_ownership_service](../modules/pm_ownership_service.md), [schemas_pm](../modules/schemas_pm.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `app_authority.AuthorityError`
3. `app_authority.internal_authority`
4. `not_found.NotFoundError`
5. `app_authority.AuthorityError`
6. `app_authority.AuthorityError`
7. `identity_service.IdentityService.actor_context`
8. `identity_service.IdentityService`
9. `app_authority.AuthorityError`
10. `models_pm.PMProjectOwner`
11. `models_identity.CommandAudit`
12. `schemas_pm.PMProjectOwnerRead`

## Touches

- [app_authority](../modules/app_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [models_pm](../modules/models_pm.md)
- [not_found](../modules/not_found.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [schemas_pm](../modules/schemas_pm.md)

## Behavior

This workflow starts at `pm_ownership_service.PMOwnershipService.update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
