# ReleaseService_archive

**Entry point:** `release_service.ReleaseService.archive`
**Modules involved:** [app_authority](../modules/app_authority.md), [models_release](../modules/models_release.md), [release_service](../modules/release_service.md), [time](../modules/time.md)

> Archive a historical release with provenance; its status, links and history stay.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `time.utc_now`
3. `models_release.ReleaseHistoryEntry`

## Touches

- [app_authority](../modules/app_authority.md)
- [models_release](../modules/models_release.md)
- [release_service](../modules/release_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `release_service.ReleaseService.archive`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
