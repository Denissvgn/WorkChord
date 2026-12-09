# DiscussionService_retry

**Entry point:** `discussion_service.DiscussionService.retry`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [discussion_service](../modules/discussion_service.md), [not_found](../modules/not_found.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `commands.PlanningConflict`
3. `app_authority.internal_authority`
4. `time.utc_now`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [discussion_service](../modules/discussion_service.md)
- [not_found](../modules/not_found.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `discussion_service.DiscussionService.retry`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
