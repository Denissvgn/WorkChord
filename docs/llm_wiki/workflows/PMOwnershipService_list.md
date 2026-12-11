# PMOwnershipService_list

**Entry point:** `pm_ownership_service.PMOwnershipService.list`
**Modules involved:** [app_authority](../modules/app_authority.md), [not_found](../modules/not_found.md), [pm_ownership_service](../modules/pm_ownership_service.md), [schemas_pm](../modules/schemas_pm.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `not_found.NotFoundError`
3. `schemas_pm.PMProjectOwnerRead`

## Touches

- [app_authority](../modules/app_authority.md)
- [not_found](../modules/not_found.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [schemas_pm](../modules/schemas_pm.md)

## Behavior

This workflow starts at `pm_ownership_service.PMOwnershipService.list`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
