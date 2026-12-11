# PMHarnessService__member

**Entry point:** `pm_harness_service.PMHarnessService._member`
**Modules involved:** [app_authority](../modules/app_authority.md), [not_found](../modules/not_found.md), [pm_harness_service](../modules/pm_harness_service.md), [pm_ownership_service](../modules/pm_ownership_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `pm_ownership_service.lock_pm_team`
2. `app_authority.internal_authority`
3. `not_found.NotFoundError`
4. `app_authority.AuthorityError`

## Touches

- [app_authority](../modules/app_authority.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)

## Behavior

This workflow starts at `pm_harness_service.PMHarnessService._member`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
