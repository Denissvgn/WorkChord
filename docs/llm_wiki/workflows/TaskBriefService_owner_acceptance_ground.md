# TaskBriefService_owner_acceptance_ground

**Entry point:** `task_brief_service.TaskBriefService.owner_acceptance_ground`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [owner_acceptance](../modules/owner_acceptance.md), [review_provenance](../modules/review_provenance.md), [task_brief_service](../modules/task_brief_service.md)

> Why the caller may accept this task as owner, or the refusal with the step that works for them.

Under the different-publisher policy an owner may set that policy aside for one task. Without it
the ordinary review is open to every owner who did not contribute, so an owner acceptance is
only for work the owner did by hand.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_owner_override`
2. `review_provenance.different_publisher_required`
3. `owner_acceptance.is_recorded_executor`
4. `owner_acceptance.foreign_execution`
5. `app_authority.AuthorityError`
6. `app_authority.AuthorityError`
7. `commands.PlanningConflict`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [owner_acceptance](../modules/owner_acceptance.md)
- [review_provenance](../modules/review_provenance.md)
- [task_brief_service](../modules/task_brief_service.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService.owner_acceptance_ground`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
