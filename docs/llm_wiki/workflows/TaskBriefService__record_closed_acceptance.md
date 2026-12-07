# TaskBriefService__record_closed_acceptance

**Entry point:** `task_brief_service.TaskBriefService._record_closed_acceptance`
**Modules involved:** [authority](../modules/authority.md), [commands](../modules/commands.md), [identity_service](../modules/identity_service.md), [models_task_brief](../modules/models_task_brief.md), [review_provenance](../modules/review_provenance.md), [task_brief_service](../modules/task_brief_service.md), [task_replacement_service](../modules/task_replacement_service.md), [task_review_projection](../modules/task_review_projection.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `authority.require_project`
2. `authority.AuthorityError`
3. `authority.AuthorityError`
4. `commands.PlanningConflict`
5. `task_replacement_service.require_acceptable`
6. `identity_service.acting_principal_id`
7. `authority.AuthorityError`
8. `task_review_projection.acting_reviewer_contributed`
9. `authority.AuthorityError`
10. `review_provenance.different_publisher_required`
11. `authority.require_owner_override`
12. `time.utc_now`
13. `models_task_brief.TaskReviewRecord`

## Touches

- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [identity_service](../modules/identity_service.md)
- [models_task_brief](../modules/models_task_brief.md)
- [review_provenance](../modules/review_provenance.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService._record_closed_acceptance`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
