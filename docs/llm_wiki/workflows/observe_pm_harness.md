# observe_pm_harness

**Entry point:** `pm_harness_service.observe_pm_harness`
**Modules involved:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [pm_harness_service](../modules/pm_harness_service.md), [time](../modules/time.md)

> Update presence only for the installation that actually authenticated.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `config.get_settings`
2. `time.utc_now`
3. `config.get_settings`
4. `app_authority.internal_authority`

## Touches

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `pm_harness_service.observe_pm_harness`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
