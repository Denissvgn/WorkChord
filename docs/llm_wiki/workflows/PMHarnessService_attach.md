# PMHarnessService_attach

**Entry point:** `pm_harness_service.PMHarnessService.attach`
**Modules involved:** [app_authority](../modules/app_authority.md), [models_pm](../modules/models_pm.md), [pm_harness_service](../modules/pm_harness_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.AuthorityError`
2. `app_authority.AuthorityError`
3. `app_authority.internal_authority`
4. `app_authority.AuthorityError`
5. `app_authority.AuthorityError`
6. `time.utc_now`
7. `app_authority.internal_authority`
8. `models_pm.PMHarnessInstallation`
9. `app_authority.AuthorityError`

## Touches

- [app_authority](../modules/app_authority.md)
- [models_pm](../modules/models_pm.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `pm_harness_service.PMHarnessService.attach`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
