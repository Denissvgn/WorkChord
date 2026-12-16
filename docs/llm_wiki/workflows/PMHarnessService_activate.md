# PMHarnessService_activate

**Entry point:** `pm_harness_service.PMHarnessService.activate`
**Modules involved:** [app_authority](../modules/app_authority.md), [models_pm](../modules/models_pm.md), [pm_harness_service](../modules/pm_harness_service.md), [quota_coverage](../modules/quota_coverage.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.AuthorityError`
2. `app_authority.AuthorityError`
3. `quota_coverage.require_coverage`
4. `time.utc_now`
5. `app_authority.internal_authority`
6. `app_authority.AuthorityError`
7. `models_pm.PMHarnessSession`

## Touches

- [app_authority](../modules/app_authority.md)
- [models_pm](../modules/models_pm.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [quota_coverage](../modules/quota_coverage.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `pm_harness_service.PMHarnessService.activate`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
