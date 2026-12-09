# TaskBriefService__owner_accept

**Entry point:** `task_brief_service.TaskBriefService._owner_accept`
**Modules involved:** [commands](../modules/commands.md), [refusal_next_steps](../modules/refusal_next_steps.md), [review_provenance](../modules/review_provenance.md), [task_brief_service](../modules/task_brief_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.current_command`
2. `review_provenance.different_publisher_required`
3. `commands.PlanningConflict`
4. `refusal_next_steps.ReviewRefused`

## Touches

- [commands](../modules/commands.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [task_brief_service](../modules/task_brief_service.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService._owner_accept`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
