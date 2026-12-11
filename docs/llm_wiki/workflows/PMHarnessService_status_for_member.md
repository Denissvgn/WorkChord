# PMHarnessService_status_for_member

**Entry point:** `pm_harness_service.PMHarnessService.status_for_member`
**Modules involved:** [app_authority](../modules/app_authority.md), [pm_harness_service](../modules/pm_harness_service.md), [schemas_pm](../modules/schemas_pm.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `app_authority.internal_authority`
3. `schemas_pm.PMHarnessStatus`

## Touches

- [app_authority](../modules/app_authority.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [schemas_pm](../modules/schemas_pm.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `pm_harness_service.PMHarnessService.status_for_member`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
